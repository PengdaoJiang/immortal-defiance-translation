#!/usr/bin/env python3
"""Deterministic source preparation, segmentation, audit, and search.

The immutable baseline is never written. Every critical-text change must be
declared in data/editorial/patches.json and anchored to the locked source hash.
"""

from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import io
import json
import os
import re
import sqlite3
import statistics
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from functools import wraps
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any, Callable, Iterable, Sequence

try:
    from scripts.m3_m2_validation_reuse import (
        M3M2AcceptanceReuseError,
        M3M2AcceptanceReuseProof,
        M3M2GuardReadSet,
        _M3_M2_REUSE_PROOF_SEAL,
        m3_m2_reuse_code_sha256s,
        m3_m2_snapshot_binding,
        require_current_m3_m2_reuse,
    )
except ModuleNotFoundError:
    from m3_m2_validation_reuse import (  # type: ignore[no-redef]
        M3M2AcceptanceReuseError,
        M3M2AcceptanceReuseProof, M3M2GuardReadSet, _M3_M2_REUSE_PROOF_SEAL,
        m3_m2_reuse_code_sha256s, m3_m2_snapshot_binding,
        require_current_m3_m2_reuse,
    )

try:
    from scripts import pipeline_governance as _pipeline_governance
except ModuleNotFoundError:  # Direct execution: python scripts/novel_pipeline.py
    import pipeline_governance as _pipeline_governance  # type: ignore[no-redef]
try:
    from scripts import m2_recall_projection as _m2_recall_projection
except ModuleNotFoundError:  # Direct execution: python scripts/novel_pipeline.py
    import m2_recall_projection as _m2_recall_projection  # type: ignore[no-redef]

TASK_RECEIPT_CONTEXT_POLICIES = _pipeline_governance.TASK_RECEIPT_CONTEXT_POLICIES
TASK_RECEIPT_HEADER = _pipeline_governance.TASK_RECEIPT_HEADER
TASK_RECEIPT_ROLES = _pipeline_governance.TASK_RECEIPT_ROLES
TASK_RECEIPT_STATUSES = _pipeline_governance.TASK_RECEIPT_STATUSES
read_dossier_subject_sha256 = _pipeline_governance.read_dossier_subject_sha256
resolve_accepted_receipt_scope = _pipeline_governance.resolve_accepted_receipt_scope
validate_adjudication_receipt = _pipeline_governance.validate_adjudication_receipt
validate_codex_artifact_receipts = _pipeline_governance.validate_codex_artifact_receipts
validate_producer_receipt = _pipeline_governance.validate_producer_receipt
validate_receipt_chain = _pipeline_governance.validate_receipt_chain
validate_task_receipt_role = _pipeline_governance.validate_task_receipt_role
is_canonical_codex_task_id = _pipeline_governance.is_canonical_codex_task_id
_governance_validate_task_receipts = _pipeline_governance.validate_task_receipts
_governance_receipt_output_path_is_staging = (
    _pipeline_governance.receipt_output_path_is_staging
)


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "project.json"
TASK_RECEIPTS_PATH = ROOT / "data" / "governance" / "task-receipts.tsv"
M2_CONSOLIDATED_RECEIPTS_PATH = (
    ROOT / "build" / "staging" / "nomenclature" / "m2-consolidated-receipts.tsv"
)
M2_REPAIR_CANDIDATE_ROOT = (
    ROOT / "build" / "staging" / "nomenclature" / "m2-repair-candidate"
)
M2_ACCIDENTAL_PREWRITE_INCIDENT_ID = "M2-ACCIDENTAL-PREWRITE-20260828"
M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH = (
    ROOT
    / "data"
    / "governance"
    / "incidents"
    / "M2-ACCIDENTAL-PREWRITE-20260828.json"
)
M2_ACCIDENTAL_PREWRITE_INCIDENT_SHA256 = (
    "BDE455BFF0834BC5A4A02A3F49B35542063EEDD59D003AF677B8323C20650FDF"
)
M2_ACCIDENTAL_PREWRITE_CONTINUATION_ID = (
    "M2-ACCIDENTAL-PREWRITE-20260828-M1-CONTINUATION-20260831"
)
M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH = (
    ROOT
    / "data"
    / "governance"
    / "incidents"
    / "M2-ACCIDENTAL-PREWRITE-20260828-M1-CONTINUATION-20260831.json"
)
M2_ACCIDENTAL_PREWRITE_CONTINUATION_SHA256 = (
    "15F01C1F259A60FE2E7A1312680F3153C6291163ED00712AFFC805662595705F"
)
M2_RECOVERY_ROUTE_SUCCESSOR_ID = "M2-RECOVERY-M0-ROUTE-SUCCESSOR-20260919"
M2_RECOVERY_ROUTE_SUCCESSOR_PATH = (
    ROOT / "data/governance/incidents" / f"{M2_RECOVERY_ROUTE_SUCCESSOR_ID}.json"
)
M2_RECOVERY_ROUTE_SUCCESSOR_SHA256 = (
    "7741458AD460B46B784A6CA44BCABDC2B6FFED4C3378F06C9E8B9D5C7D551A35"
)
M0_OPERATIONAL_COMPATIBILITY_PATH = (
    ROOT / "data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json"
)
M0_OPERATIONAL_COMPATIBILITY_SHA256 = "6CA0201A92993A439F05ED3D4C4A776D82BD4EC770CBE08AC0B4B6F676FEF48D"
M3_CONSOLIDATED_RECEIPTS_PATH = (
    ROOT / "build" / "staging" / "nomenclature" / "m3-consolidated-receipts.tsv"
)
M3_CANDIDATE_ROOT = (
    ROOT / "build" / "staging" / "nomenclature" / "m3-candidate"
)
M4_CONSOLIDATED_RECEIPTS_PATH = (
    ROOT / "build" / "staging" / "editorial" / "m4-consolidated-receipts.tsv"
)


def validate_task_receipts(
    receipt_path: Path | None = None,
) -> dict[str, Any]:
    """Re-export governance validation while honoring patched workspace globals."""
    return _governance_validate_task_receipts(
        receipt_path or TASK_RECEIPTS_PATH,
        workspace_root=ROOT,
    )


def _with_nomenclature_receipt_context(function):
    """End fixed-input receipt reuse before the read-only validator returns."""
    @wraps(function)
    def validate(*args, **kwargs):
        try:
            with _pipeline_governance.receipt_validation_context():
                return function(*args, **kwargs)
        except _pipeline_governance.ReceiptValidationDriftError as exc:
            raise PipelineError(str(exc)) from exc
    return validate


def _receipt_output_path_is_staging(output_path: str) -> bool:
    """Re-export staging detection while honoring the active workspace root."""
    return _governance_receipt_output_path_is_staging(
        output_path,
        workspace_root=ROOT,
    )


GATE_PATH = ROOT / "data" / "editorial" / "gate.json"
MILESTONE_CONTRACT_PATH = ROOT / "data" / "editorial" / "milestones.json"
TRANSLATION_VOLUME_PLAN_PATH = (
    ROOT / "data" / "editorial" / "translation-volume-plan.tsv"
)
TRANSLATION_VOLUME_PLAN_HEADER = (
    "checkpoint_id",
    "volume_id",
    "first_source_unit",
    "last_source_unit",
    "expected_units",
    "expected_paragraphs",
    "zh_characters_reference",
    "delivery_order",
)
TRANSLATION_VOLUME_PLAN_CONTRACT_PROJECTION = "translation-volume-plan-contract-v1"
TRANSLATION_WORK_PACKAGES_PATH = (
    ROOT / "data" / "editorial" / "translation-work-packages.json"
)
PILOT_APPROVAL_PATH = ROOT / "data" / "editorial" / "pilot-approval.json"
STYLE_FREEZE_PATH = ROOT / "data" / "editorial" / "style-freeze.json"
DELIVERY_GATE_PATH = ROOT / "data" / "editorial" / "delivery-gate.json"
FULL_DRAFT_APPROVAL_PATH = (
    ROOT / "data" / "editorial" / "full-draft-approval.json"
)
M5_TARGET_SNAPSHOT_PATH = (
    ROOT / "data" / "editorial" / "m5-full-draft-snapshot.json"
)
M5_TARGET_ARCHIVE_PATH = (
    ROOT / "build" / "stage-snapshots" / "M5-full-draft.zip"
)
BILINGUAL_EDIT_APPROVAL_PATH = (
    ROOT / "data" / "editorial" / "bilingual-edit-approval.json"
)
M6_TARGET_SNAPSHOT_PATH = (
    ROOT / "data" / "editorial" / "m6-bilingual-approved-snapshot.json"
)
M6_TARGET_ARCHIVE_PATH = (
    ROOT / "build" / "stage-snapshots" / "M6-bilingual-approved.zip"
)
BOOK_MASTER_APPROVAL_PATH = (
    ROOT / "data" / "editorial" / "book-master-approval.json"
)
LOCAL_MASTER_CHECKSUMS_PATH = (
    ROOT / "data" / "editorial" / "local-master-checksums.json"
)
FINAL_QA_PATH = ROOT / "data" / "editorial" / "final-qa.json"
TRANSLATION_ISSUES_PATH = ROOT / "data" / "editorial" / "translation-issues.tsv"
TRANSLATION_DIR = ROOT / "translation" / "en" / "units"
METADATA_TRANSLATION_PATH = ROOT / "translation" / "en" / "metadata.json"
ALIGNMENT_STATUS_PATH = ROOT / "data" / "alignment" / "status.tsv"
CHINESE_REVIEW_STATUS_PATH = ROOT / "data" / "alignment" / "zh-review.tsv"
ISSUE_SCOPES_PATH = ROOT / "data" / "editorial" / "issue-scopes.tsv"
RESEARCH_SOURCES_PATH = ROOT / "data" / "research" / "sources.tsv"
TERMBASE_DIR = ROOT / "data" / "termbase"
TERMBASE_MANIFEST_PATH = TERMBASE_DIR / "corpus-manifest.json"
NOMENCLATURE_DIR = ROOT / "data" / "nomenclature"
NOMENCLATURE_MANIFEST_PATH = NOMENCLATURE_DIR / "manifest.json"
N0_INVENTORY_COVERAGE_PATH = NOMENCLATURE_DIR / "n0-inventory-coverage.tsv"
M2_NOMENCLATURE_SNAPSHOT_PATH = (
    ROOT / "data" / "editorial" / "m2-chinese-nomenclature-snapshot.json"
)
M2_SEED_OBLIGATIONS_PATH = NOMENCLATURE_DIR / "m2-seed-obligations.tsv"
M3_NAMING_SNAPSHOT_PATH = (
    ROOT / "data" / "editorial" / "m3-english-naming-snapshot.json"
)
M2_NOMENCLATURE_SNAPSHOT_NOTES = (
    "Captured from the complete Chinese-only N0-N1 projection after Codex "
    "production, independent counter-review, and adjudication; English-stage fields "
    "and external novel translations remain excluded."
)
M2_REOPENED_ENGLISH_HISTORY_WARNING = (
    "N2-N4 rows are preserved as historical review input after the captured M2 "
    "snapshot became stale; they are not current English naming authority"
)
M3_NAMING_SNAPSHOT_NOTES = (
    "Captured from the complete N2-N4 English naming projection after declared-package "
    "Codex production, independent counter-review, adjudication, and canonical "
    "termbase promotion; existing translations of this novel remain excluded."
)
TRANSLATION_STATUSES = {"pilot-draft", "draft", "review", "approved", "stale"}
CHINESE_REVIEW_STATUSES = {
    "unreviewed",
    "scanned",
    "repaired",
    "needs-review",
    "unresolvable",
    "approved",
}
CHINESE_REVIEW_FINAL_STATUSES = {"unresolvable", "approved"}
CHINESE_REVIEW_HEADER = (
    "scope_id",
    "kind",
    "volume_id",
    "declared_chapter",
    "declared_occurrence",
    "review_status",
    "source_critical_sha256",
    "producer_receipt_id",
    "review_receipt_id",
    "adjudication_receipt_id",
    "dossier_path",
    "updated_at",
    "issue_ids",
    "notes",
)
M1_ALIGNMENT_BATCH_MAX_SOURCE_UNITS = 12
M1_ALIGNMENT_BATCH_MAX_HAN_CHARACTERS = 60_000
M1_ALIGNMENT_BATCH_DOSSIER_REQUIRED_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "input_manifest_sha256",
    "subject_sha256",
    "scope_records",
}
M1_ALIGNMENT_SCOPE_RECORD_REQUIRED_KEYS = {
    "scope_id",
    "scope_subject_sha256",
    "source_critical_sha256",
    "review_status",
    "issue_ids",
}
M1_ALIGNMENT_REVIEW_REQUIRED_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "producer_receipt_id",
    "producer_output_sha256",
    "subject_sha256",
    "scope_reviews",
}
M1_ALIGNMENT_SCOPE_REVIEW_REQUIRED_KEYS = {
    "scope_id",
    "scope_subject_sha256",
    "recommendation",
}
M1_ALIGNMENT_ADJUDICATION_REQUIRED_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "producer_receipt_id",
    "review_receipt_id",
    "review_output_sha256",
    "subject_sha256",
    "disposition",
    "scope_adjudications",
}
M1_ALIGNMENT_SCOPE_ADJUDICATION_REQUIRED_KEYS = {
    "scope_id",
    "scope_subject_sha256",
    "disposition",
}
N0_INVENTORY_STATUSES = {
    "unreviewed",
    "scanned",
    "needs-review",
    "inventoried",
    "no-new-items",
}
N0_INVENTORY_FINAL_STATUSES = {"inventoried", "no-new-items"}
M2_N0_BATCH_MAX_SOURCE_UNITS = M1_ALIGNMENT_BATCH_MAX_SOURCE_UNITS
M2_N0_BATCH_MAX_HAN_CHARACTERS = M1_ALIGNMENT_BATCH_MAX_HAN_CHARACTERS
N0_INVENTORY_HEADER = (
    "scope_id",
    "kind",
    "volume_id",
    "inventory_status",
    "source_critical_sha256",
    "review_batch_id",
    "producer_receipt_id",
    "review_receipt_id",
    "adjudication_receipt_id",
    "dossier_path",
    "updated_at",
    "item_ids",
    "notes",
)
N0_INVENTORY_LEGACY_HEADER = tuple(
    field for field in N0_INVENTORY_HEADER if field != "review_batch_id"
)
M2_N0_PRODUCER_REQUIRED_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "input_manifest_sha256",
    "subject_sha256",
    "scope_records",
}
M2_N0_SCOPE_RECORD_REQUIRED_KEYS = {
    "scope_id",
    "scope_subject_sha256",
    "source_critical_sha256",
    "inventory_status",
    "item_ids",
}
M2_N0_REVIEW_REQUIRED_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "producer_receipt_id",
    "producer_output_sha256",
    "subject_sha256",
    "scope_reviews",
}
M2_N0_SCOPE_REVIEW_REQUIRED_KEYS = {
    "scope_id",
    "scope_subject_sha256",
    "recommendation",
}
M2_N0_ADJUDICATION_REQUIRED_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "producer_receipt_id",
    "review_receipt_id",
    "review_output_sha256",
    "subject_sha256",
    "disposition",
    "scope_adjudications",
}
M2_N0_SCOPE_ADJUDICATION_REQUIRED_KEYS = {
    "scope_id",
    "scope_subject_sha256",
    "disposition",
}
M2_N1_PRODUCER_REQUIRED_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "input_manifest_sha256",
    "subject_sha256",
    "item_records",
}
M2_N1_ITEM_RECORD_REQUIRED_KEYS = {
    "item_id",
    "item_subject_sha256",
}
M2_N1_UPSTREAM_DISPOSITIONS = {
    "supported-upstream",
    "local-authorial-recombination",
    "no-upstream-after-search",
    "unresolvable-source",
}
M2_N1_REVIEW_REQUIRED_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "producer_receipt_id",
    "producer_output_sha256",
    "subject_sha256",
    "item_reviews",
}
M2_N1_ITEM_REVIEW_REQUIRED_KEYS = {
    "item_id",
    "item_subject_sha256",
    "recommendation",
}
M2_N1_ADJUDICATION_REQUIRED_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "producer_receipt_id",
    "review_receipt_id",
    "review_output_sha256",
    "subject_sha256",
    "disposition",
    "item_adjudications",
}
M2_N1_ITEM_ADJUDICATION_REQUIRED_KEYS = {
    "item_id",
    "item_subject_sha256",
    "disposition",
}
M3_N2N4_PRODUCER_REQUIRED_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "input_manifest_sha256",
    "subject_sha256",
    "item_records",
}
M3_N2N4_ITEM_RECORD_REQUIRED_KEYS = {
    "item_id",
    "m2_item_subject_sha256",
    "item_subject_sha256",
}
M3_N2_DISPOSITIONS = {
    "attested-professional-correspondence",
    "analytical-equivalent",
    "no-qualified-correspondence-after-search",
    "proper-name-pinyin-route",
    "not-applicable-low-risk-local",
}
M3_N2N4_REVIEW_REQUIRED_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "producer_receipt_id",
    "producer_output_sha256",
    "subject_sha256",
    "item_reviews",
}
M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS = {
    "item_id",
    "item_subject_sha256",
    "recommendation",
}
M3_N2N4_ADJUDICATION_REQUIRED_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "producer_receipt_id",
    "review_receipt_id",
    "review_output_sha256",
    "subject_sha256",
    "disposition",
    "item_adjudications",
}
M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS = {
    "item_id",
    "item_subject_sha256",
    "disposition",
    "selected_rendering_id",
}
M2_SEED_OBLIGATION_HEADER = (
    "obligation_id",
    "zh_form",
    "allowed_kinds",
    "allowed_depths",
    "canonical_owner_id",
)
LOCAL_MASTER_REQUIRED_PATHS = {
    "build/master/immortal-defiance.en.txt",
    "build/master/immortal-defiance.bilingual.jsonl",
    "build/master/manifest.json",
}
MILESTONE_IDS = tuple(f"M{index}" for index in range(8))
ISSUE_SCOPE_HEADER = ("issue_id", "scope_id", "relation", "notes")
ISSUE_HEADER = (
    "issue_id",
    "severity",
    "category",
    "status",
    "source_location",
    "observed",
    "proposal",
    "confidence",
    "evidence_or_next_action",
    "notes",
)
TRANSLATION_ISSUE_HEADER = (
    "issue_id",
    "scope_kind",
    "scope_id",
    "severity",
    "category",
    "status",
    "summary",
    "owner_task_id",
    "resolution",
    "updated_at",
    "notes",
)
TRANSLATION_ISSUE_SEVERITIES = {"low", "medium", "high", "critical"}
TRANSLATION_ISSUE_STATUSES = {"open", "in-review", "resolved", "waived"}
TRANSLATION_ISSUE_CATEGORIES = {
    "accuracy",
    "omission",
    "terminology",
    "name",
    "style",
    "register",
    "continuity",
    "formatting",
    "other",
}
TERMBASE_STATUSES = {"provisional", "freeze-candidate", "approved", "deprecated"}
TERMBASE_TABLE_SCHEMAS = {
    "entities": (
        "entity_id",
        "zh_canonical",
        "pinyin",
        "category",
        "en_preferred",
        "status",
        "first_source_unit",
        "description",
        "notes",
    ),
    "terms": (
        "term_id",
        "zh",
        "pinyin",
        "category",
        "en_preferred",
        "en_forbidden",
        "status",
        "first_source_unit",
        "definition_or_scope",
        "evidence",
        "notes",
    ),
    "aliases": (
        "alias_id",
        "entity_id",
        "relation_type",
        "zh_alias",
        "en_alias",
        "valid_from_unit",
        "valid_to_unit",
        "status",
        "notes",
    ),
    "relations": (
        "relation_id",
        "subject_entity_id",
        "relation_type",
        "object_entity_id",
        "valid_from_unit",
        "valid_to_unit",
        "status",
        "evidence_or_note",
    ),
    "term-variants": (
        "term_variant_id",
        "term_id",
        "zh_variant",
        "relation_type",
        "first_source_unit",
        "status",
        "notes",
    ),
}
NOMENCLATURE_TABLE_SCHEMAS = {
    "items": (
        "item_id",
        "zh_form",
        "kind",
        "first_source_unit",
        "context_anchor",
        "depth",
        "cultural_density",
        "recurrence_scope",
        "mistranslation_risk",
        "source_status",
        "alignment_issue_ids",
        "research_status",
        "canonical_owner_id",
        "notes",
    ),
    "chinese-origins": (
        "claim_id",
        "item_id",
        "claim_type",
        "lineage",
        "claim_text",
        "source_id",
        "locator",
        "evidence_excerpt_or_fact",
        "accessed_at",
        "evidence_receipt_id",
        "status",
        "notes",
    ),
    "forms": (
        "form_id",
        "item_id",
        "zh_form",
        "relation_type",
        "first_source_unit",
        "context_anchor",
        "source_status",
        "alignment_issue_ids",
        "notes",
    ),
    "english-precedents": (
        "precedent_id",
        "item_id",
        "domain",
        "english_form",
        "sense_scope",
        "source_id",
        "locator",
        "evidence_type",
        "cultural_assumptions",
        "strengths",
        "risks",
        "status",
        "notes",
    ),
    "rendering-candidates": (
        "rendering_id",
        "item_id",
        "english_form",
        "strategy",
        "register",
        "semantic_review",
        "ecological_review",
        "phonology_review",
        "morphology_review",
        "false_association_review",
        "derivatives",
        "status",
        "review_receipt_id",
        "notes",
    ),
    "name-analysis": (
        "name_analysis_id",
        "item_id",
        "structure_type",
        "surname_zh",
        "given_name_zh",
        "pinyin_form",
        "literal_elements",
        "allusion_or_resonance",
        "relationship_scope",
        "disclosure_constraint",
        "recommended_strategy",
        "status",
        "review_receipt_id",
        "notes",
    ),
    "dossiers": (
        "dossier_id",
        "item_id",
        "stage",
        "research_batch_id",
        "dossier_path",
        "producer_receipt_id",
        "review_receipt_id",
        "adjudication_receipt_id",
        "status",
        "notes",
    ),
}
NOMENCLATURE_ITEM_KINDS = {
    "person-name",
    "nickname",
    "alias",
    "title",
    "epithet",
    "place",
    "organization",
    "realm",
    "technique",
    "ability",
    "formation",
    "artifact",
    "material",
    "species",
    "institution",
    "measure",
    "time-expression",
    "scripture-or-text",
    "allusion",
    "cultural-concept",
    "poetic-compound",
    "ordinary-noun",
    "other",
}
NOMENCLATURE_RESEARCH_STATUSES = {
    "inventoried",
    "zh-researching",
    "zh-reviewed",
    "en-researching",
    "en-reviewed",
    "rendering-review",
    "approved",
    "deprecated",
}
NOMENCLATURE_SOURCE_STATUSES = {
    "clean",
    "source-question",
    "resolved",
    "unresolvable-source",
}
NOMENCLATURE_ZH_COMPLETE_STATUSES = {
    "zh-reviewed",
    "en-researching",
    "en-reviewed",
    "rendering-review",
    "approved",
    "deprecated",
}
NOMENCLATURE_ORIGIN_LINEAGES = {
    "classical",
    "confucian",
    "daoist-philosophical",
    "daoist-religious",
    "chinese-buddhist",
    "indic-buddhist-upstream",
    "other-external-upstream",
    "medical",
    "alchemy",
    "astronomy-calendar",
    "divination",
    "institutional",
    "folk",
    "modern",
    "authorial-recombination",
    "uncertain",
}
NOMENCLATURE_CLAIM_TYPES = {
    "form",
    "historical-sense",
    "established-sense",
    "novel-sense",
    "allusion",
    "name-structure",
    "authorial-formation",
}
NOMENCLATURE_FORM_RELATIONS = {
    "orthographic-variant",
    "alias-surface",
    "abbreviation",
    "title-surface",
    "other",
}
NOMENCLATURE_NAME_KINDS = {
    "person-name",
    "nickname",
    "alias",
    "title",
    "epithet",
}
NOMENCLATURE_NAME_STRUCTURES = {
    "han-surname-given",
    "compound-surname-given",
    "nickname",
    "courtesy-or-style",
    "daoist-name",
    "title",
    "meaning-name",
    "non-han-or-uncertain",
}
NOMENCLATURE_CANDIDATE_STATUSES = {
    "proposed",
    "shortlisted",
    "rejected",
    "approved",
}
NOMENCLATURE_ORIGIN_STATUSES = {
    "proposed",
    "supported",
    "disputed",
    "superseded",
}
NOMENCLATURE_PRECEDENT_STATUSES = {
    "recorded",
    "verified",
    "excluded",
    "deprecated",
}
NOMENCLATURE_NAME_ANALYSIS_STATUSES = {
    "proposed",
    "reviewed",
    "approved",
    "superseded",
}
NOMENCLATURE_RENDERING_STRATEGIES = {
    "pinyin",
    "established-term",
    "semantic-calque",
    "descriptive-compound",
    "hybrid",
    "literary-neologism",
}
RESEARCH_SOURCE_HEADER = (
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
)
RESEARCH_SOURCE_TIERS = {
    "project-authority",
    "provenance-only",
    "integrity-control",
    "primary-source",
    "authoritative-reference",
    "peer-reviewed-research",
    "scholarly-monograph",
    "institutional-terminology",
}
RESEARCH_SOURCE_KINDS = {
    "local-corpus",
    "project-record",
    "classical-text",
    "scripture-edition",
    "critical-edition",
    "dictionary",
    "terminology-database",
    "journal-article",
    "monograph",
    "institutional-reference",
}
RESEARCH_SOURCE_AUTHORITIES = {
    "project-only",
    "primary",
    "scholarly",
    "institutional",
}
PROFESSIONAL_ENGLISH_SOURCE_TIERS = {
    "authoritative-reference",
    "peer-reviewed-research",
    "scholarly-monograph",
    "institutional-terminology",
}
PROFESSIONAL_SOURCE_KINDS = {
    "critical-edition",
    "dictionary",
    "terminology-database",
    "journal-article",
    "monograph",
    "institutional-reference",
}
UPSTREAM_CHINESE_SOURCE_TIERS = {
    "primary-source",
    "authoritative-reference",
    "peer-reviewed-research",
    "scholarly-monograph",
    "institutional-terminology",
}
CANDIDATE_CATEGORY_TO_NOMENCLATURE_KINDS = {
    "person": {"person-name"},
    "author": {"person-name"},
    "manifestation": {"person-name"},
    "ancient-god": {"person-name"},
    "title-person": {"title"},
    "sect": {"organization"},
    "organization": {"organization"},
    "clan": {"organization"},
    "artifact": {"artifact"},
    "star-domain": {"place"},
    "planet": {"place"},
    "state": {"place"},
    "place": {"place"},
    "realm-place": {"place"},
    "continent": {"place"},
    "realm": {"realm"},
    "transition-realm": {"realm"},
    "realm-and-soul-form": {"realm"},
    "tribulation-sequence": {"realm"},
    "power-title": {"title"},
    "ability": {"ability"},
    "core-concept": {"cultural-concept"},
    "cultivation-concept": {"cultural-concept"},
    "soul-concept": {"cultural-concept"},
    "energy": {"cultural-concept"},
    "artifact-class": {"artifact"},
    "cultivated-object": {"artifact", "material"},
    "method": {"technique"},
    "technique-and-object": {"technique", "artifact"},
    "formation": {"formation"},
}
ENTITY_CATEGORIES = {
    "person",
    "author",
    "sect",
    "organization",
    "clan",
    "title-person",
    "artifact",
    "place",
    "state",
    "planet",
    "star-domain",
    "realm-place",
    "continent",
    "manifestation",
    "named-individual",
    "ancient-god",
}
TERM_CATEGORIES = {
    "core-concept",
    "energy",
    "realm",
    "realm-and-soul-form",
    "transition-realm",
    "tribulation-sequence",
    "power-title",
    "cultivated-object",
    "ability",
    "soul-concept",
    "cultivation-concept",
    "method",
    "technique-and-object",
    "formation",
    "artifact-class",
    "technique",
    "material",
    "species",
    "institution",
    "measure",
    "time-expression",
    "scripture-or-text",
    "allusion",
    "poetic-compound",
    "ordinary-noun",
    "other",
}
NOMENCLATURE_KIND_TO_OWNER_CATEGORIES = {
    "person-name": {
        "person",
        "author",
        "manifestation",
        "ancient-god",
    },
    "nickname": {
        "person",
        "author",
        "manifestation",
        "ancient-god",
        "named-individual",
    },
    "alias": {
        "person",
        "author",
        "manifestation",
        "ancient-god",
        "named-individual",
    },
    # Personal titles are conceptually owned by their person entity when the
    # title is an alias/form, while freestanding ranks may have term owners.
    "title": {
        "person",
        "author",
        "manifestation",
        "ancient-god",
        "title-person",
        "power-title",
    },
    "epithet": {"person", "title-person", "power-title"},
    "place": {
        "place",
        "state",
        "planet",
        "star-domain",
        "realm-place",
        "continent",
    },
    "organization": {"sect", "organization", "clan"},
    "realm": {
        "realm",
        "realm-and-soul-form",
        "transition-realm",
        "tribulation-sequence",
    },
    "technique": {"method", "technique", "technique-and-object"},
    "ability": {"ability"},
    "formation": {"formation"},
    "artifact": {
        "artifact",
        "artifact-class",
        "cultivated-object",
        "technique-and-object",
    },
    "material": {"material", "cultivated-object"},
    "species": {"species"},
    "institution": {"institution"},
    "measure": {"measure"},
    "time-expression": {"time-expression"},
    "scripture-or-text": {"scripture-or-text"},
    "allusion": {"allusion"},
    "cultural-concept": {
        "core-concept",
        "cultivation-concept",
        "soul-concept",
        "energy",
    },
    "poetic-compound": {"poetic-compound"},
    "ordinary-noun": {"ordinary-noun"},
    "other": {"other"},
}
ALIAS_RELATION_TYPES = {"nickname", "hypocoristic", "pseudonym", "title"}
ENTITY_RELATION_TYPES = {
    "assumed_identity",
    "second_true_body",
    "manifestation_of",
    "demonic_thought_of",
}
TERM_VARIANT_RELATION_TYPES = {"explicit-realm-form"}
REQUIRED_EDITORIAL_DECISIONS = (
    "local_source_structure_policy_accepted",
    "target_language_confirmed",
    "full_text_alignment_completed",
    "chinese_nomenclature_research_completed",
    "english_naming_system_approved",
    "pilot_translation_approved",
    "style_guide_frozen",
    "intended_use_confirmed",
)
DELIVERY_EDITORIAL_DECISIONS = (
    "full_draft_accepted",
    "bilingual_edit_approved",
    "local_master_accepted",
)
DELIVERY_REQUIRED_LOCK_PATHS = {
    "full_draft_accepted": {
        "data/editorial/full-draft-approval.json",
        "data/editorial/m5-full-draft-snapshot.json",
        "build/stage-snapshots/M5-full-draft.zip",
    },
    "bilingual_edit_approved": {
        "data/editorial/bilingual-edit-approval.json",
        "data/editorial/m6-bilingual-approved-snapshot.json",
        "build/stage-snapshots/M6-bilingual-approved.zip",
    },
    "local_master_accepted": {
        "data/editorial/book-master-approval.json",
        "data/editorial/local-master-checksums.json",
        "data/editorial/final-qa.json",
    },
}
DECISION_REQUIRED_LOCK_PATHS = {
    "local_source_structure_policy_accepted": {
        "data/research/decisions.tsv",
        "data/research/structure-evidence.tsv",
        "data/editorial/milestones.json",
        "data/editorial/translation-volume-plan.tsv",
        "docs/editorial/source-policy.md",
    },
    "target_language_confirmed": {
        "project.json",
        "data/research/decisions.tsv",
    },
    "full_text_alignment_completed": {
        "data/alignment/zh-review.tsv",
        "data/editorial/issues.tsv",
        "data/editorial/issue-scopes.tsv",
        "data/editorial/patches.json",
        "data/editorial/typo-candidates.tsv",
    },
    "chinese_nomenclature_research_completed": {
        "data/editorial/m2-chinese-nomenclature-snapshot.json",
    },
    "english_naming_system_approved": {
        "data/editorial/m3-english-naming-snapshot.json",
        "data/nomenclature/manifest.json",
        "data/nomenclature/items.tsv",
        "data/nomenclature/english-precedents.tsv",
        "data/nomenclature/rendering-candidates.tsv",
        "data/nomenclature/name-analysis.tsv",
        "data/research/sources.tsv",
        "data/termbase/entities.tsv",
        "data/termbase/terms.tsv",
        "data/termbase/aliases.tsv",
        "data/termbase/relations.tsv",
        "data/termbase/term-variants.tsv",
    },
    "pilot_translation_approved": {
        "data/editorial/pilot-approval.json",
        "schemas/pilot-approval.schema.json",
    },
    "style_guide_frozen": {
        "data/editorial/style-freeze.json",
        "docs/editorial/translation-style-guide.md",
        "docs/editorial/taste-profile.md",
        "schemas/style-freeze.schema.json",
    },
    "intended_use_confirmed": {
        "data/editorial/use-scope.json",
    },
}
TRANSLATION_TOP_LEVEL_KEYS = {
    "schema_version",
    "source_unit_id",
    "source_critical_sha256",
    "status",
    "chapter_title_en",
    "notes",
    "segments",
}
TRANSLATION_SEGMENT_KEYS = {
    "target_segment_id",
    "source_paragraph_ids",
    "en",
    "notes",
}
TRANSLATION_REQUIRED_KEYS = {
    "schema_version",
    "source_unit_id",
    "source_critical_sha256",
    "status",
    "segments",
}
TRANSLATION_SEGMENT_REQUIRED_KEYS = {
    "target_segment_id",
    "source_paragraph_ids",
    "en",
}

CN_DIGITS = {
    "零": 0,
    "〇": 0,
    "一": 1,
    "二": 2,
    "两": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
}
CN_UNITS = {"十": 10, "百": 100, "千": 1000, "万": 10000}
NUMERAL_CHARS = "0-9零〇一二两三四五六七八九十百千万"
VOLUME_RE = re.compile(
    rf"^第(?P<number>[{NUMERAL_CHARS}]+)卷(?:\s+(?P<title>.*))?$"
)
CHAPTER_RE = re.compile(
    rf"^第(?P<start>[{NUMERAL_CHARS}]+)章"
    rf"(?:(?:\s*[-—–－~～至]\s*)第?(?P<end>[{NUMERAL_CHARS}]+)章)?"
    rf"(?:\s*(?P<title>.*))?$"
)
HAN_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")


class PipelineError(RuntimeError):
    """A validation failure that must stop the pipeline."""

    def __init__(
        self, message: str, *, report: dict[str, Any] | None = None
    ) -> None:
        super().__init__(message)
        self.report = report


@dataclass
class LineRecord:
    source_line: int
    raw: str
    text: str
    patch_ids: list[str] = field(default_factory=list)
    split_part: int = 0


@dataclass
class Volume:
    volume_id: str
    ordinal: int
    declared_number: int
    title_zh: str
    heading_critical: str
    heading_diplomatic: str
    source_line: int
    record_index: int
    unit_count: int = 0
    patch_ids: list[str] = field(default_factory=list)


@dataclass
class SourceUnit:
    source_unit_id: str
    ordinal: int
    volume_id: str
    volume_number: int
    volume_title_zh: str
    declared_start: int
    declared_end: int
    declared_occurrence: int
    heading_kind: str
    title_zh: str
    heading_critical: str
    heading_diplomatic: str
    source_line_start: int
    source_line_end: int
    paragraph_count: int
    character_count: int
    source_anchor_sha256: str
    critical_sha256: str
    flags: list[str]
    patch_ids: list[str] = field(default_factory=list)


@dataclass
class Paragraph:
    paragraph_id: str
    source_unit_id: str
    ordinal: int
    source_line: int
    zh_diplomatic: str
    zh_critical: str
    diplomatic_sha256: str
    critical_sha256: str
    patch_ids: list[str]


@dataclass
class Corpus:
    volumes: list[Volume]
    units: list[SourceUnit]
    paragraphs: list[Paragraph]
    paratext_paragraphs: list[Paragraph]
    coverage: dict[str, Any]


def structure_signature(volumes: Sequence[Volume], units: Sequence[SourceUnit]) -> str:
    """Lock the ordered structural identity, not merely aggregate counts."""
    payload = {
        "volumes": [
            {
                "ordinal": volume.ordinal,
                "volume_id": volume.volume_id,
                "declared_number": volume.declared_number,
                "title_zh": volume.title_zh,
                "heading_critical": volume.heading_critical,
                "source_line": volume.source_line,
            }
            for volume in volumes
        ],
        "units": [
            {
                "ordinal": unit.ordinal,
                "source_unit_id": unit.source_unit_id,
                "volume_id": unit.volume_id,
                "declared_start": unit.declared_start,
                "declared_end": unit.declared_end,
                "declared_occurrence": unit.declared_occurrence,
                "heading_kind": unit.heading_kind,
                "title_zh": unit.title_zh,
                "heading_critical": unit.heading_critical,
                "source_line_start": unit.source_line_start,
                "source_anchor_sha256": unit.source_anchor_sha256,
            }
            for unit in units
        ],
    }
    serialized = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return sha256_text(serialized)


def structure_topology_signature(
    volumes: Sequence[Volume], units: Sequence[SourceUnit]
) -> str:
    """Lock ordered structural facts while deliberately excluding wording."""
    payload = {
        "volumes": [
            {
                "ordinal": volume.ordinal,
                "volume_id": volume.volume_id,
                "declared_number": volume.declared_number,
                "source_line": volume.source_line,
            }
            for volume in volumes
        ],
        "units": [
            {
                "ordinal": unit.ordinal,
                "source_unit_id": unit.source_unit_id,
                "volume_id": unit.volume_id,
                "declared_start": unit.declared_start,
                "declared_end": unit.declared_end,
                "declared_occurrence": unit.declared_occurrence,
                "heading_kind": unit.heading_kind,
                "source_line_start": unit.source_line_start,
            }
            for unit in units
        ],
    }
    serialized = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return sha256_text(serialized)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def canonical_payload_sha256(value: Any) -> str:
    return sha256_text(
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
    )


SUBJECT_EXCLUDED_KEYS = {
    "producer_receipt_id",
    "review_receipt_id",
    "adjudication_receipt_id",
    "dossier_path",
    "evidence_receipt_id",
    "updated_at",
    "captured_at",
    "frozen_at",
}


def governed_subject_payload(value: Any, *, exclude_status: bool = True) -> Any:
    """Strip governance metadata while retaining the governed literary payload."""
    if isinstance(value, dict):
        excluded = SUBJECT_EXCLUDED_KEYS | ({"status"} if exclude_status else set())
        return {
            key: governed_subject_payload(item, exclude_status=exclude_status)
            for key, item in value.items()
            if key not in excluded
        }
    if isinstance(value, list):
        return [
            governed_subject_payload(item, exclude_status=exclude_status)
            for item in value
        ]
    return value


def governed_subject_sha256(value: Any, *, exclude_status: bool = True) -> str:
    return canonical_payload_sha256(
        governed_subject_payload(value, exclude_status=exclude_status)
    )


def build_input_fingerprint(config: dict[str, Any]) -> str:
    """Hash every tracked input that can change a generated report or index."""
    paths = [
        CONFIG_PATH,
        Path(__file__).resolve(),
        Path(__file__).with_name("pipeline_governance.py").resolve(),
        TASK_RECEIPTS_PATH,
        ROOT / "data" / "governance" / "schema.md",
        Path(__file__).with_name("m2_recovery_successor.py").resolve(),
        M0_OPERATIONAL_COMPATIBILITY_PATH,
        M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH,
        M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH,
        M2_RECOVERY_ROUTE_SUCCESSOR_PATH,
        ROOT / "docs/workflow/m0-operational-compatibility-20261003.md",
        ROOT / "docs/workflow/route-revision-20260919.md",
        ROOT / "AGENTS.md",
        ROOT / "docs" / "editorial" / "codex-governance.md",
        ROOT / "schemas" / "translation-unit.schema.json",
        ROOT / "schemas" / "metadata-translation.schema.json",
        ROOT / "schemas" / "translation-work-packages.schema.json",
        ROOT / "schemas" / "chinese-alignment-record.schema.json",
        ROOT / "schemas" / "pilot-approval.schema.json",
        ROOT / "schemas" / "style-freeze.schema.json",
        ROOT / "docs" / "editorial" / "translation-style-guide.md",
        ROOT / "docs" / "editorial" / "taste-profile.md",
        ROOT / "data" / "source" / "baseline.json",
        ROOT / config["cleaning_log_path"],
        ROOT / config["source_path"],
        ROOT / config["patches_path"],
        ROOT / "data" / "editorial" / "issues.tsv",
        ROOT / "data" / "editorial" / "typo-candidates.tsv",
        ISSUE_SCOPES_PATH,
        RESEARCH_SOURCES_PATH,
        GATE_PATH,
        MILESTONE_CONTRACT_PATH,
        TRANSLATION_VOLUME_PLAN_PATH,
        TRANSLATION_WORK_PACKAGES_PATH,
        PILOT_APPROVAL_PATH,
        STYLE_FREEZE_PATH,
        DELIVERY_GATE_PATH,
        FULL_DRAFT_APPROVAL_PATH,
        M5_TARGET_SNAPSHOT_PATH,
        M5_TARGET_ARCHIVE_PATH,
        BILINGUAL_EDIT_APPROVAL_PATH,
        M6_TARGET_SNAPSHOT_PATH,
        M6_TARGET_ARCHIVE_PATH,
        BOOK_MASTER_APPROVAL_PATH,
        LOCAL_MASTER_CHECKSUMS_PATH,
        FINAL_QA_PATH,
        TRANSLATION_ISSUES_PATH,
        ALIGNMENT_STATUS_PATH,
        CHINESE_REVIEW_STATUS_PATH,
        N0_INVENTORY_COVERAGE_PATH,
        M2_NOMENCLATURE_SNAPSHOT_PATH,
        M2_SEED_OBLIGATIONS_PATH,
        M3_NAMING_SNAPSHOT_PATH,
        NOMENCLATURE_MANIFEST_PATH,
        NOMENCLATURE_DIR / "schema.md",
    ]
    paths.extend(
        TERMBASE_DIR / f"{table_name}.tsv"
        for table_name in TERMBASE_TABLE_SCHEMAS
    )
    paths.extend(
        NOMENCLATURE_DIR / f"{table_name}.tsv"
        for table_name in NOMENCLATURE_TABLE_SCHEMAS
    )
    paths.extend(sorted(TRANSLATION_DIR.glob("*.json")))
    paths.append(METADATA_TRANSLATION_PATH)
    if TASK_RECEIPTS_PATH.exists():
        try:
            with TASK_RECEIPTS_PATH.open(
                "r", encoding="utf-8", newline=""
            ) as handle:
                receipt_reader = csv.DictReader(handle, delimiter="\t")
                if tuple(receipt_reader.fieldnames or ()) == TASK_RECEIPT_HEADER:
                    for row in receipt_reader:
                        output_value = row.get("output_path", "")
                        if not output_value or Path(output_value).is_absolute():
                            continue
                        candidate = (ROOT / output_value).resolve()
                        try:
                            candidate.relative_to(ROOT.resolve())
                        except ValueError:
                            continue
                        paths.append(candidate)
        except (OSError, csv.Error):
            pass
    # Retired recall/count files can still be named in historical locks. Their
    # bytes are no longer current inputs, including through indirect references.
    retired_termbase_paths = {
        (TERMBASE_DIR / name).resolve()
        for name in ("candidates.tsv", "candidate-links.tsv", "corpus-manifest.json")
    }
    # v2 evidence is referenced through manifests rather than receipt output rows.
    # Include referenced bytes as well as locks: witness drift must invalidate QA.
    pending = [NOMENCLATURE_MANIFEST_PATH,
               ROOT / "data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json",
               ROOT / "data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json"]
    visited: set[Path] = set()
    while pending:
        evidence_path = pending.pop().resolve()
        if evidence_path in visited or evidence_path in retired_termbase_paths:
            continue
        visited.add(evidence_path)
        paths.append(evidence_path)
        if evidence_path.suffix != ".json" or not evidence_path.is_file():
            continue
        try:
            nodes = [load_json(evidence_path)]
            while nodes:
                node = nodes.pop()
                if isinstance(node, dict):
                    value = node.get("path")
                    if isinstance(value, str) and "sha256" in node and not Path(value).is_absolute():
                        dependency = (ROOT / value).resolve()
                        if dependency.is_relative_to(ROOT.resolve()):
                            pending.append(dependency)
                    nodes.extend(node.values())
                elif isinstance(node, list):
                    nodes.extend(node)
        except (PipelineError, OSError, ValueError, TypeError):
            pass  # Changed/malformed bytes are hashed; normal QA rejects them.
    master_root = ROOT / "build" / "master"
    if master_root.exists():
        paths.extend(sorted(path for path in master_root.rglob("*") if path.is_file()))
    for decision_path in (GATE_PATH, DELIVERY_GATE_PATH):
        gate_document = load_json(decision_path)
        artifact_locks = gate_document.get("artifact_locks", {})
        if isinstance(artifact_locks, dict):
            for locks in artifact_locks.values():
                if isinstance(locks, list):
                    for lock in locks:
                        if isinstance(lock, dict) and isinstance(lock.get("path"), str):
                            candidate = Path(lock["path"])
                            if not candidate.is_absolute():
                                paths.append(ROOT / candidate)
    master_checksum_document = load_json(LOCAL_MASTER_CHECKSUMS_PATH)
    master_files = master_checksum_document.get("files", [])
    if isinstance(master_files, list):
        for row in master_files:
            if not isinstance(row, dict):
                continue
            path_value = row.get("path")
            if not isinstance(path_value, str) or Path(path_value).is_absolute():
                continue
            candidate = (ROOT / path_value).resolve()
            try:
                candidate.relative_to(ROOT.resolve())
            except ValueError:
                continue
            if Path(path_value).as_posix().startswith("build/master/"):
                paths.append(candidate)
    digest = hashlib.sha256()
    for path in paths:
        if path.resolve() in retired_termbase_paths:
            continue
        try:
            relative = path.relative_to(ROOT).as_posix()
        except ValueError:
            relative = path.as_posix()
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        if path.exists():
            digest.update(path.read_bytes())
        else:
            digest.update(b"<missing>")
        digest.update(b"\0")
    return digest.hexdigest().upper()


def build_is_fresh(config: dict[str, Any]) -> bool:
    build_dir = ROOT / config["build_dir"]
    required_outputs = [
        build_dir / "zh-critical.txt",
        build_dir / "corpus.sqlite3",
        build_dir / "reports" / "source-audit.json",
        build_dir / "reports" / "termbase-audit.json",
        build_dir / "reports" / "chinese-alignment-qa.json",
        build_dir / "reports" / "nomenclature-qa.json",
        build_dir / "reports" / "translation-qa.json",
        build_dir / "reports" / "translation-issues-qa.json",
        build_dir / "reports" / "pretranslation-gate.json",
        build_dir / "reports" / "milestones.json",
        build_dir / "runs" / "latest.json",
    ]
    if not all(path.exists() for path in required_outputs):
        return False
    try:
        latest = load_json(build_dir / "runs" / "latest.json")
        current_fingerprint = build_input_fingerprint(config)
        if latest.get("input_fingerprint") != current_fingerprint:
            return False
        expected_critical_hash = latest.get("critical_sha256")
        if not isinstance(expected_critical_hash, str) or not re.fullmatch(
            r"[A-F0-9]{64}", expected_critical_hash
        ):
            return False
        if (
            sha256_bytes((build_dir / "zh-critical.txt").read_bytes())
            != expected_critical_hash
        ):
            return False
        report_hashes = {
            "source_audit_sha256": build_dir / "reports" / "source-audit.json",
            "termbase_audit_sha256": build_dir / "reports" / "termbase-audit.json",
            "chinese_alignment_audit_sha256": build_dir
            / "reports"
            / "chinese-alignment-qa.json",
            "nomenclature_audit_sha256": build_dir
            / "reports"
            / "nomenclature-qa.json",
            "milestones_report_sha256": build_dir
            / "reports"
            / "milestones.json",
            "translation_qa_sha256": build_dir
            / "reports"
            / "translation-qa.json",
            "translation_issues_qa_sha256": build_dir
            / "reports"
            / "translation-issues-qa.json",
            "pretranslation_gate_sha256": build_dir
            / "reports"
            / "pretranslation-gate.json",
        }
        for key, path in report_hashes.items():
            expected_hash = latest.get(key)
            if not isinstance(expected_hash, str) or not re.fullmatch(
                r"[A-F0-9]{64}", expected_hash
            ):
                return False
            if sha256_bytes(path.read_bytes()) != expected_hash:
                return False
        inspection = inspect_search_index(
            build_dir / "corpus.sqlite3",
            expected_input_fingerprint=current_fingerprint,
            expected_critical_sha256=latest.get("critical_sha256"),
            expected_source_units=latest.get("source_units"),
            expected_paragraphs=latest.get("paragraphs"),
            expected_search_documents=latest.get("search_documents"),
        )
        return bool(inspection["valid"])
    except PipelineError:
        return False


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise PipelineError(f"JSON root must be an object: {path}")
        return value
    except FileNotFoundError as exc:
        raise PipelineError(f"Required file is missing: {path}") from exc
    except json.JSONDecodeError as exc:
        raise PipelineError(f"Invalid JSON in {path}: {exc}") from exc


def _load_termbase_table(
    termbase_dir: Path,
    table_name: str,
    errors: list[str],
    *,
    current_view: Any | None = None,
) -> list[dict[str, str]]:
    """Read a TSV; an explicit view uses the canonical logical table path."""
    path = termbase_dir / f"{table_name}.tsv"
    logical_path = f"data/termbase/{table_name}.tsv"

    def location():
        return Path(logical_path) if current_view is not None else path.relative_to(ROOT)

    expected_header = TERMBASE_TABLE_SCHEMAS[table_name]
    try:
        if current_view is None:
            with path.open("r", encoding="utf-8", newline="") as handle:
                raw_rows = list(csv.reader(handle, delimiter="\t"))
        else:
            raw_rows = list(csv.reader(
                io.StringIO(current_view.read_bytes(logical_path).decode("utf-8"), newline=""),
                delimiter="\t",
            ))
    except FileNotFoundError:
        errors.append(f"{location()}: required table is missing")
        return []
    if not raw_rows:
        errors.append(f"{location()}: table is empty")
        return []
    header = tuple(raw_rows[0])
    if header != expected_header:
        errors.append(
            f"{location()}: header {header!r} does not match "
            f"required schema {expected_header!r}"
        )
        return []
    rows: list[dict[str, str]] = []
    for line_number, values in enumerate(raw_rows[1:], start=2):
        if len(values) != len(expected_header):
            errors.append(
                f"{location()}:{line_number}: expected "
                f"{len(expected_header)} columns, found {len(values)}"
            )
            continue
        row = dict(zip(expected_header, values, strict=True))
        row["_line_number"] = str(line_number)
        rows.append(row)
    return rows


def validate_termbase(
    config: dict[str, Any],
    corpus: Corpus,
    diplomatic_text: str,
    diplomatic_lines: Sequence[str],
    critical_records: Sequence[LineRecord],
    *,
    termbase_dir: Path = TERMBASE_DIR,
    current_view: Any | None = None,
) -> dict[str, Any]:
    """Validate current five-table termbase integrity and source anchors."""
    errors: list[str] = []
    critical_anchor_errors: list[str] = []
    warnings: list[str] = []
    tables = {
        name: _load_termbase_table(
            termbase_dir, name, errors, current_view=current_view
        )
        for name in TERMBASE_TABLE_SCHEMAS
    }
    critical_lines_by_source: defaultdict[int, list[str]] = defaultdict(list)
    for record in critical_records:
        critical_lines_by_source[record.source_line].append(record.text)

    def critical_unit_text(unit: SourceUnit) -> str:
        return "\n".join(
            text
            for source_line in range(unit.source_line_start, unit.source_line_end + 1)
            for text in critical_lines_by_source.get(source_line, ())
        )
    unit_by_id = {unit.source_unit_id: unit for unit in corpus.units}
    unit_ordinal = {unit.source_unit_id: unit.ordinal for unit in corpus.units}

    def table_prefix(table_name: str, row: dict[str, str]) -> str:
        return f"data/termbase/{table_name}.tsv:{row['_line_number']}"

    def require_fields(
        table_name: str,
        row: dict[str, str],
        fields: Sequence[str],
    ) -> None:
        for field_name in fields:
            if not row.get(field_name):
                errors.append(
                    f"{table_prefix(table_name, row)}: {field_name} must not be empty"
                )

    def validate_unique_id(
        table_name: str,
        rows: Sequence[dict[str, str]],
        field_name: str,
        pattern: str,
    ) -> None:
        seen: dict[str, str] = {}
        for row in rows:
            value = row.get(field_name, "")
            prefix = table_prefix(table_name, row)
            if not re.fullmatch(pattern, value):
                errors.append(f"{prefix}: invalid {field_name} {value!r}")
            if value in seen:
                errors.append(
                    f"{prefix}: duplicate {field_name} {value!r}; first at {seen[value]}"
                )
            else:
                seen[value] = prefix

    validate_unique_id("entities", tables["entities"], "entity_id", r"ENT-\d{4}")
    validate_unique_id("terms", tables["terms"], "term_id", r"TERM-\d{4}")
    validate_unique_id("aliases", tables["aliases"], "alias_id", r"ALIAS-\d{4}")
    validate_unique_id("relations", tables["relations"], "relation_id", r"REL-\d{4}")
    validate_unique_id(
        "term-variants",
        tables["term-variants"],
        "term_variant_id",
        r"TERMVAR-\d{4}",
    )
    entity_by_id = {row["entity_id"]: row for row in tables["entities"]}
    term_by_id = {row["term_id"]: row for row in tables["terms"]}
    canonical_by_id: dict[str, tuple[str, dict[str, str]]] = {
        **{identifier: ("entity", row) for identifier, row in entity_by_id.items()},
        **{identifier: ("term", row) for identifier, row in term_by_id.items()},
    }
    for table_name, rows, id_field, zh_field, categories in (
        ("entities", tables["entities"], "entity_id", "zh_canonical", ENTITY_CATEGORIES),
        ("terms", tables["terms"], "term_id", "zh", TERM_CATEGORIES),
    ):
        for row in rows:
            require_fields(
                table_name,
                row,
                (id_field, zh_field, "pinyin", "category", "en_preferred", "status"),
            )
            prefix = table_prefix(table_name, row)
            if row["category"] not in categories:
                errors.append(f"{prefix}: unsupported category {row['category']!r}")
            if row["status"] not in TERMBASE_STATUSES:
                errors.append(f"{prefix}: unsupported status {row['status']!r}")
            zh = row[zh_field]
            unit_id = row["first_source_unit"]
            if not unit_id:
                if table_name == "entities" and row["category"] == "author":
                    continue
                warnings.append(
                    f"{prefix}: first_source_unit is intentionally unresolved"
                )
                continue
            unit = unit_by_id.get(unit_id)
            if unit is None:
                errors.append(f"{prefix}: unknown first_source_unit {unit_id!r}")
                continue
            unit_text = critical_unit_text(unit)
            if zh not in unit_text:
                critical_anchor_errors.append(
                    f"{prefix}: {zh!r} does not occur in recorded first unit {unit_id}"
                )

    for row in tables["aliases"]:
        require_fields(
            "aliases",
            row,
            (
                "alias_id",
                "entity_id",
                "relation_type",
                "zh_alias",
                "en_alias",
                "valid_from_unit",
                "status",
            ),
        )
        prefix = table_prefix("aliases", row)
        if row["entity_id"] not in entity_by_id:
            errors.append(f"{prefix}: unknown entity_id {row['entity_id']!r}")
        if row["relation_type"] not in ALIAS_RELATION_TYPES:
            errors.append(f"{prefix}: unsupported relation_type {row['relation_type']!r}")
        if row["status"] not in TERMBASE_STATUSES:
            errors.append(f"{prefix}: unsupported status {row['status']!r}")
        for field_name in ("valid_from_unit", "valid_to_unit"):
            unit_id = row[field_name]
            if unit_id and unit_id not in unit_by_id:
                errors.append(f"{prefix}: unknown {field_name} {unit_id!r}")
        first_unit = unit_by_id.get(row["valid_from_unit"])
        if first_unit is not None:
            first_unit_text = critical_unit_text(first_unit)
            if row["zh_alias"] not in first_unit_text:
                critical_anchor_errors.append(
                    f"{prefix}: alias {row['zh_alias']!r} does not occur in "
                    f"valid_from_unit {row['valid_from_unit']}"
                )
        if (
            row["valid_from_unit"] in unit_ordinal
            and row["valid_to_unit"] in unit_ordinal
            and unit_ordinal[row["valid_to_unit"]] < unit_ordinal[row["valid_from_unit"]]
        ):
            errors.append(f"{prefix}: valid_to_unit precedes valid_from_unit")

    for row in tables["term-variants"]:
        require_fields(
            "term-variants",
            row,
            (
                "term_variant_id",
                "term_id",
                "zh_variant",
                "relation_type",
                "first_source_unit",
                "status",
            ),
        )
        prefix = table_prefix("term-variants", row)
        if row["term_id"] not in term_by_id:
            errors.append(f"{prefix}: unknown term_id {row['term_id']!r}")
        if row["relation_type"] not in TERM_VARIANT_RELATION_TYPES:
            errors.append(f"{prefix}: unsupported relation_type {row['relation_type']!r}")
        if row["status"] not in TERMBASE_STATUSES:
            errors.append(f"{prefix}: unsupported status {row['status']!r}")
        unit = unit_by_id.get(row["first_source_unit"])
        if unit is None:
            errors.append(
                f"{prefix}: unknown first_source_unit {row['first_source_unit']!r}"
            )
        else:
            unit_text = critical_unit_text(unit)
            if row["zh_variant"] not in unit_text:
                critical_anchor_errors.append(
                    f"{prefix}: {row['zh_variant']!r} does not occur in recorded "
                    f"first unit {row['first_source_unit']}"
                )

    relation_keys: set[tuple[str, str, str, str, str]] = set()
    for row in tables["relations"]:
        require_fields(
            "relations",
            row,
            (
                "relation_id",
                "subject_entity_id",
                "relation_type",
                "object_entity_id",
                "valid_from_unit",
                "status",
            ),
        )
        prefix = table_prefix("relations", row)
        for field_name in ("subject_entity_id", "object_entity_id"):
            if row[field_name] not in entity_by_id:
                errors.append(f"{prefix}: unknown {field_name} {row[field_name]!r}")
        if row["subject_entity_id"] == row["object_entity_id"]:
            errors.append(f"{prefix}: subject and object must be different entities")
        if row["relation_type"] not in ENTITY_RELATION_TYPES:
            errors.append(f"{prefix}: unsupported relation_type {row['relation_type']!r}")
        if row["status"] not in TERMBASE_STATUSES:
            errors.append(f"{prefix}: unsupported status {row['status']!r}")
        for field_name in ("valid_from_unit", "valid_to_unit"):
            unit_id = row[field_name]
            if unit_id and unit_id not in unit_by_id:
                errors.append(f"{prefix}: unknown {field_name} {unit_id!r}")
        first_unit = unit_by_id.get(row["valid_from_unit"])
        subject = entity_by_id.get(row["subject_entity_id"])
        object_entity = entity_by_id.get(row["object_entity_id"])
        if first_unit is not None and subject is not None and object_entity is not None:
            first_unit_text = "\n".join(
                diplomatic_lines[
                    first_unit.source_line_start - 1 : first_unit.source_line_end
                ]
            )
            missing_names = [
                entity["zh_canonical"]
                for entity in (subject, object_entity)
                if entity["zh_canonical"] not in first_unit_text
            ]
            if missing_names:
                errors.append(
                    f"{prefix}: relation names {missing_names!r} do not occur in "
                    f"valid_from_unit {row['valid_from_unit']}"
                )
        if (
            row["valid_from_unit"] in unit_ordinal
            and row["valid_to_unit"] in unit_ordinal
            and unit_ordinal[row["valid_to_unit"]] < unit_ordinal[row["valid_from_unit"]]
        ):
            errors.append(f"{prefix}: valid_to_unit precedes valid_from_unit")
        key = (
            row["subject_entity_id"],
            row["relation_type"],
            row["object_entity_id"],
            row["valid_from_unit"],
            row["valid_to_unit"],
        )
        if key in relation_keys:
            errors.append(f"{prefix}: duplicate semantic relation {key!r}")
        relation_keys.add(key)

    critical_text = "\r\n".join(record.text for record in critical_records) + "\r\n"
    # M0 retains every schema, reference, ownership and diplomatic-evidence
    # check. Current critical spelling belongs to downstream naming, which
    # must not prevent M1 from generating an accepted source correction.
    foundation_errors = list(errors)
    errors.extend(critical_anchor_errors)
    report = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "valid": not errors,
        "foundation_valid": not foundation_errors,
        "foundation_errors": foundation_errors,
        "critical_anchor_errors": critical_anchor_errors,
        "critical_text": {
            "sha256": sha256_text(critical_text),
        },
        "tables": {name: {"rows": len(rows)} for name, rows in tables.items()},
        "canonical_owners": len(canonical_by_id),
        "legacy_candidate_audit": "retired-not-revalidated",
        "warnings": warnings,
        "errors": errors,
    }
    return report


def termbase_audit_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Termbase audit",
        "",
        f"- Result: **{'PASS' if report['valid'] else 'FAIL'}**",
        f"- Foundation integrity: **{'PASS' if report.get('foundation_valid', report['valid']) else 'FAIL'}**",
        f"- Current critical-anchor errors: {len(report.get('critical_anchor_errors', []))}",
        f"- Canonical owners: {report['canonical_owners']}",
        "- Legacy candidate count audit: retired; not revalidated.",
        (
            "- Current critical SHA-256: `"
            f"{report['critical_text']['sha256']}`"
        ),
        "",
    ]
    if report["warnings"]:
        lines.extend(["## Warnings", ""])
        lines.extend(f"- {warning}" for warning in report["warnings"])
        lines.append("")
    if report["errors"]:
        lines.extend(["## Errors", ""])
        lines.extend(f"- {error}" for error in report["errors"])
        lines.append("")
    return "\n".join(lines)


def atomic_write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def atomic_write_text(path: Path, text: str, *, newline: str = "\n") -> None:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if newline != "\n":
        normalized = normalized.replace("\n", newline)
    atomic_write_bytes(path, normalized.encode("utf-8"))


def write_json(path: Path, value: Any) -> None:
    atomic_write_text(
        path,
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=False) + "\n",
    )


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    text = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    atomic_write_text(path, text)


def parse_numeral(value: str) -> int:
    if value.isdigit():
        return int(value)
    total = 0
    section = 0
    number = 0
    for char in value:
        if char in CN_DIGITS:
            number = CN_DIGITS[char]
        elif char in CN_UNITS:
            unit = CN_UNITS[char]
            if unit == 10000:
                total += (section + number) * unit
                section = 0
                number = 0
            else:
                if number == 0:
                    number = 1
                section += number * unit
                number = 0
        else:
            raise PipelineError(f"Unsupported Chinese numeral: {value!r}")
    return total + section + number


def parse_volume_heading(text: str) -> tuple[int, str] | None:
    match = VOLUME_RE.fullmatch(text)
    if not match:
        return None
    return parse_numeral(match.group("number")), (match.group("title") or "").strip()


def parse_chapter_heading(text: str) -> tuple[int, int, str] | None:
    match = CHAPTER_RE.fullmatch(text)
    if not match:
        return None
    start = parse_numeral(match.group("start"))
    end = parse_numeral(match.group("end")) if match.group("end") else start
    if end < start:
        raise PipelineError(f"Descending chapter range: {text}")
    return start, end, (match.group("title") or "").strip()


def load_config() -> dict[str, Any]:
    return load_json(CONFIG_PATH)


def read_and_validate_baseline(
    config: dict[str, Any],
) -> tuple[bytes, str, list[str], dict[str, Any]]:
    source_path = ROOT / config["source_path"]
    raw = source_path.read_bytes()
    expected = config["expected_source"]
    actual_hash = sha256_bytes(raw)
    if actual_hash != expected["sha256"].upper():
        raise PipelineError(
            f"Source hash mismatch: expected {expected['sha256']}, got {actual_hash}"
        )
    if len(raw) != expected["bytes"]:
        raise PipelineError(
            f"Source size mismatch: expected {expected['bytes']}, got {len(raw)}"
        )
    if raw.startswith(b"\xef\xbb\xbf"):
        raise PipelineError("Source unexpectedly contains a UTF-8 BOM")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise PipelineError(f"Source is not strict UTF-8: {exc}") from exc
    crlf_count = text.count("\r\n")
    if crlf_count != expected["crlf_count"]:
        raise PipelineError(
            f"CRLF count mismatch: expected {expected['crlf_count']}, got {crlf_count}"
        )
    without_crlf = text.replace("\r\n", "")
    if "\r" in without_crlf or "\n" in without_crlf:
        raise PipelineError("Source contains a lone CR or LF")
    if not text.endswith("\r\n"):
        raise PipelineError("Source must end with CRLF")
    lines = text[:-2].split("\r\n")
    if len(lines) != crlf_count:
        raise PipelineError("Physical-line reconstruction failed")
    stats = {
        "path": config["source_path"],
        "sha256": actual_hash,
        "bytes": len(raw),
        "physical_lines": len(lines),
        "crlf_count": crlf_count,
        "characters_including_newlines": len(text),
        "characters_excluding_newlines": len(without_crlf),
        "blank_lines": sum(1 for line in lines if line == ""),
        "nonblank_lines": sum(1 for line in lines if line != ""),
        "han_characters": len(HAN_RE.findall(text)),
        "ends_with_crlf": True,
        "utf8_bom": False,
    }
    return raw, text, lines, stats


def validate_baseline_manifest(config: dict[str, Any]) -> dict[str, Any]:
    manifest_path = ROOT / "data" / "source" / "baseline.json"
    manifest = load_json(manifest_path)
    if manifest.get("schema_version") != 1:
        raise PipelineError("Baseline manifest schema_version must be 1")
    current = manifest.get("current_clean_baseline")
    if not isinstance(current, dict):
        raise PipelineError("Baseline manifest current_clean_baseline must be an object")
    expected = config["expected_source"]
    comparisons = {
        "path": config["source_path"],
        "bytes": expected["bytes"],
        "physical_lines_crlf": expected["crlf_count"],
        "sha256": expected["sha256"],
    }
    for key, value in comparisons.items():
        if current.get(key) != value:
            raise PipelineError(
                f"Baseline manifest disagrees with project.json for {key}: "
                f"{current.get(key)!r} != {value!r}"
            )
    evidence_path_value = manifest.get("cleaning_evidence")
    if evidence_path_value != config["cleaning_log_path"]:
        raise PipelineError("Baseline manifest cleaning_evidence path disagrees with project.json")
    evidence_path = ROOT / config["cleaning_log_path"]
    if not evidence_path.exists():
        raise PipelineError(f"Cleaning evidence is missing: {evidence_path}")
    evidence_hash = sha256_bytes(evidence_path.read_bytes())
    if manifest.get("cleaning_evidence_sha256") != evidence_hash:
        raise PipelineError(
            "Cleaning evidence hash differs from the locked baseline manifest"
        )
    return manifest


def validate_patch_ledger(
    patch_doc: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, Any]]:
    if patch_doc.get("schema_version") != 1:
        raise PipelineError("Patch ledger schema_version must be 1")
    if patch_doc.get("application_model") != "line-anchored-first-then-ordered-global":
        raise PipelineError("Patch ledger application_model is missing or unsupported")
    if patch_doc.get("baseline_sha256", "").upper() != config["expected_source"][
        "sha256"
    ].upper():
        raise PipelineError("Patch ledger targets a different baseline hash")
    patches = patch_doc.get("patches")
    if not isinstance(patches, list):
        raise PipelineError("Patch ledger patches must be an array")
    allowed_statuses = {"approved", "proposed", "rejected", "withdrawn"}
    common_keys = {
        "patch_id",
        "issue_id",
        "status",
        "kind",
        "expected",
        "replacement",
        "reason",
        "depends_on",
    }
    issues_path = ROOT / "data" / "editorial" / "issues.tsv"
    try:
        with issues_path.open("r", encoding="utf-8", newline="") as handle:
            raw_issue_rows = list(csv.reader(handle, delimiter="\t"))
    except FileNotFoundError as exc:
        raise PipelineError(f"Issue ledger is missing: {issues_path}") from exc
    if not raw_issue_rows or tuple(raw_issue_rows[0]) != ISSUE_HEADER:
        raise PipelineError("Issue ledger header does not match the required schema")
    known_issue_ids: set[str] = set()
    for line_number, values in enumerate(raw_issue_rows[1:], start=2):
        if len(values) != len(ISSUE_HEADER):
            raise PipelineError(
                f"Issue ledger line {line_number} has {len(values)} fields, expected {len(ISSUE_HEADER)}"
            )
        issue_id = values[0]
        if not re.fullmatch(r"ISSUE-[A-Z0-9-]+", issue_id):
            raise PipelineError(
                f"Issue ledger line {line_number} has invalid issue_id {issue_id!r}"
            )
        if issue_id in known_issue_ids:
            raise PipelineError(f"Duplicate issue ID: {issue_id}")
        known_issue_ids.add(issue_id)
    seen_ids: set[str] = set()
    approved_ids_in_order: list[str] = []
    approved: list[dict[str, Any]] = []
    anchored_lines: set[int] = set()
    for index, patch in enumerate(patches, start=1):
        prefix = f"patch record {index}"
        if not isinstance(patch, dict):
            raise PipelineError(f"{prefix} must be an object")
        patch_id = patch.get("patch_id")
        if not isinstance(patch_id, str) or not patch_id:
            raise PipelineError(f"{prefix}: patch_id must be a non-empty string")
        if patch_id in seen_ids:
            raise PipelineError(f"Duplicate patch ID: {patch_id}")
        seen_ids.add(patch_id)
        if not isinstance(patch.get("issue_id"), str) or not patch["issue_id"]:
            raise PipelineError(f"{patch_id}: issue_id must be a non-empty string")
        if patch["issue_id"] not in known_issue_ids:
            raise PipelineError(
                f"{patch_id}: unknown issue_id {patch['issue_id']!r}"
            )
        status = patch.get("status")
        if status not in allowed_statuses:
            raise PipelineError(f"{patch_id}: unsupported status {status!r}")
        kind = patch.get("kind")
        if kind not in {"replace_line", "replace_text", "replace_global"}:
            raise PipelineError(f"{patch_id}: unsupported patch kind {kind!r}")
        allowed_keys = set(common_keys)
        if kind in {"replace_line", "replace_text"}:
            allowed_keys.add("source_line")
        if kind in {"replace_text", "replace_global"}:
            allowed_keys.add("expected_occurrences")
        extra_keys = sorted(set(patch) - allowed_keys)
        if extra_keys:
            raise PipelineError(f"{patch_id}: unexpected fields {extra_keys}")
        if not isinstance(patch.get("expected"), str) or not patch["expected"]:
            raise PipelineError(f"{patch_id}: expected must be a non-empty string")
        if not isinstance(patch.get("reason"), str) or not patch["reason"].strip():
            raise PipelineError(f"{patch_id}: reason must be a non-empty string")
        dependencies = patch.get("depends_on", [])
        if not isinstance(dependencies, list) or not all(
            isinstance(value, str) and value for value in dependencies
        ):
            raise PipelineError(f"{patch_id}: depends_on must be an array of patch IDs")
        if len(dependencies) != len(set(dependencies)):
            raise PipelineError(f"{patch_id}: duplicate depends_on entries")
        if kind != "replace_global" and dependencies:
            raise PipelineError(
                f"{patch_id}: depends_on is only supported for ordered global patches"
            )
        unknown_or_forward = [
            dependency
            for dependency in dependencies
            if dependency not in approved_ids_in_order
        ]
        if status == "approved" and unknown_or_forward:
            raise PipelineError(
                f"{patch_id}: dependencies must name earlier approved patches: "
                f"{unknown_or_forward}"
            )
        if kind == "replace_line":
            replacements = patch.get("replacement")
            if not isinstance(replacements, list) or not all(
                isinstance(value, str) for value in replacements
            ):
                raise PipelineError(
                    f"{patch_id}: replace_line replacement must be an array of strings"
                )
        else:
            if not isinstance(patch.get("replacement"), str) or not patch["replacement"]:
                raise PipelineError(
                    f"{patch_id}: text replacement must be a non-empty string"
                )
            if patch["replacement"] == patch["expected"]:
                raise PipelineError(f"{patch_id}: replacement is identical to expected")
            occurrences = patch.get("expected_occurrences")
            if not isinstance(occurrences, int) or isinstance(occurrences, bool) or occurrences < 1:
                raise PipelineError(
                    f"{patch_id}: expected_occurrences must be a positive integer"
                )
        if kind in {"replace_line", "replace_text"}:
            source_line = patch.get("source_line")
            if (
                not isinstance(source_line, int)
                or isinstance(source_line, bool)
                or not 1 <= source_line <= config["expected_source"]["crlf_count"]
            ):
                raise PipelineError(f"{patch_id}: invalid source_line {source_line!r}")
            if status == "approved" and source_line in anchored_lines:
                raise PipelineError(
                    f"{patch_id}: source line {source_line} already has an anchored patch; "
                    "combine the edits so the immutable baseline has one anchor"
                )
            if status == "approved":
                anchored_lines.add(source_line)
        if status == "approved":
            approved.append(patch)
            approved_ids_in_order.append(patch_id)
    return approved


def apply_patches(
    original_lines: list[str], config: dict[str, Any]
) -> tuple[list[LineRecord], list[dict[str, Any]]]:
    patch_doc = load_json(ROOT / config["patches_path"])
    approved = validate_patch_ledger(patch_doc, config)
    records = [
        LineRecord(source_line=index, raw=line, text=line)
        for index, line in enumerate(original_lines, start=1)
    ]
    patch_log: list[dict[str, Any]] = []

    # Line-anchored changes are evaluated before corpus-wide exact phrases.
    for patch in (p for p in approved if p["kind"] != "replace_global"):
        patch_id = patch["patch_id"]
        source_line = int(patch["source_line"])
        indexes = [i for i, record in enumerate(records) if record.source_line == source_line]
        if len(indexes) != 1:
            raise PipelineError(
                f"{patch_id}: expected one record for source line {source_line}, got {len(indexes)}"
            )
        index = indexes[0]
        record = records[index]
        kind = patch["kind"]
        if kind == "replace_line":
            if record.raw != patch["expected"] or record.text != patch["expected"]:
                raise PipelineError(
                    f"{patch_id}: line {source_line} anchor mismatch: {record.text!r}"
                )
            replacements = patch["replacement"]
            new_records = [
                LineRecord(
                    source_line=source_line,
                    raw=record.raw,
                    text=value,
                    patch_ids=record.patch_ids + [patch_id],
                    split_part=part,
                )
                for part, value in enumerate(replacements)
            ]
            records[index : index + 1] = new_records
            applied_occurrences = 1
            output_records = len(new_records)
        elif kind == "replace_text":
            expected_count = int(patch.get("expected_occurrences", 1))
            actual_count = record.text.count(patch["expected"])
            if actual_count != expected_count:
                raise PipelineError(
                    f"{patch_id}: line {source_line} expected {expected_count} occurrences, got {actual_count}"
                )
            record.text = record.text.replace(patch["expected"], patch["replacement"])
            record.patch_ids.append(patch_id)
            applied_occurrences = actual_count
            output_records = 1
        else:
            raise PipelineError(f"{patch_id}: unsupported patch kind {kind}")
        patch_log.append(
            {
                "patch_id": patch_id,
                "issue_id": patch.get("issue_id", ""),
                "kind": kind,
                "source_line": source_line,
                "applied_occurrences": applied_occurrences,
                "output_records": output_records,
                "reason": patch.get("reason", ""),
            }
        )

    initial_global_counts = {
        patch["patch_id"]: sum(
            record.text.count(patch["expected"]) for record in records
        )
        for patch in approved
        if patch["kind"] == "replace_global"
    }
    applied_patch_ids = {entry["patch_id"] for entry in patch_log}
    for patch in (p for p in approved if p["kind"] == "replace_global"):
        patch_id = patch["patch_id"]
        expected_count = int(patch["expected_occurrences"])
        dependencies = patch.get("depends_on", [])
        unapplied_dependencies = [
            dependency for dependency in dependencies if dependency not in applied_patch_ids
        ]
        if unapplied_dependencies:
            raise PipelineError(
                f"{patch_id}: dependencies were not applied: {unapplied_dependencies}"
            )
        if not dependencies and initial_global_counts[patch_id] != expected_count:
            raise PipelineError(
                f"{patch_id}: expected count differs from the initial global layer; "
                "declare the earlier patch dependency explicitly"
            )
        actual_count = sum(record.text.count(patch["expected"]) for record in records)
        if actual_count != expected_count:
            raise PipelineError(
                f"{patch_id}: expected {expected_count} global occurrences of "
                f"{patch['expected']!r}, got {actual_count}"
            )
        touched_lines = 0
        for record in records:
            if patch["expected"] in record.text:
                record.text = record.text.replace(patch["expected"], patch["replacement"])
                record.patch_ids.append(patch_id)
                touched_lines += 1
        patch_log.append(
            {
                "patch_id": patch_id,
                "issue_id": patch.get("issue_id", ""),
                "kind": "replace_global",
                "source_line": None,
                "applied_occurrences": actual_count,
                "touched_lines": touched_lines,
                "reason": patch.get("reason", ""),
            }
        )
        applied_patch_ids.add(patch_id)

    return records, patch_log


def segment_corpus(
    records: list[LineRecord], original_lines: list[str], config: dict[str, Any]
) -> Corpus:
    volume_markers: list[tuple[int, LineRecord, int, str]] = []
    chapter_markers: list[tuple[int, LineRecord, int, int, str]] = []
    structural_indexes: list[int] = []
    current_volume_number: int | None = None

    for index, record in enumerate(records):
        volume = parse_volume_heading(record.text)
        if volume:
            current_volume_number = volume[0]
            volume_markers.append((index, record, volume[0], volume[1]))
            structural_indexes.append(index)
            continue
        chapter = parse_chapter_heading(record.text)
        if chapter:
            if current_volume_number is None:
                raise PipelineError(
                    f"Chapter before first volume at source line {record.source_line}"
                )
            chapter_markers.append((index, record, chapter[0], chapter[1], chapter[2]))
            structural_indexes.append(index)

    volumes: list[Volume] = []
    for ordinal, (index, record, number, title) in enumerate(volume_markers, start=1):
        volumes.append(
            Volume(
                volume_id=f"V{number:02d}",
                ordinal=ordinal,
                declared_number=number,
                title_zh=title,
                heading_critical=record.text,
                heading_diplomatic=original_lines[record.source_line - 1],
                source_line=record.source_line,
                record_index=index,
                patch_ids=list(record.patch_ids),
            )
        )
    volume_by_index = sorted(volumes, key=lambda item: item.record_index)

    expected_structure = config["expected_structure"]
    if len(volumes) != expected_structure["volumes"]:
        raise PipelineError(
            f"Expected {expected_structure['volumes']} volumes, parsed {len(volumes)}"
        )
    if [v.declared_number for v in volumes] != list(
        range(1, expected_structure["volumes"] + 1)
    ):
        raise PipelineError("Volume numbers are not continuous from 1")
    if len(chapter_markers) != expected_structure["source_units"]:
        raise PipelineError(
            f"Expected {expected_structure['source_units']} source units, parsed {len(chapter_markers)}"
        )

    all_structural = sorted(set(structural_indexes))
    next_structural: dict[int, int] = {}
    for left, right in zip(all_structural, all_structural[1:]):
        next_structural[left] = right
    next_structural[all_structural[-1]] = len(records)

    number_frequency = Counter(marker[2] for marker in chapter_markers)
    number_seen: Counter[int] = Counter()
    units: list[SourceUnit] = []
    paragraphs: list[Paragraph] = []
    paratext_paragraphs: list[Paragraph] = []
    paratext_indexes = {
        index
        for index in range(all_structural[0])
        if records[index].text != ""
    }
    for ordinal, record_index in enumerate(sorted(paratext_indexes), start=1):
        record = records[record_index]
        diplomatic = original_lines[record.source_line - 1]
        paratext_paragraphs.append(
            Paragraph(
                paragraph_id=f"PT-000001-P{ordinal:04d}",
                source_unit_id="PT-000001",
                ordinal=ordinal,
                source_line=record.source_line,
                zh_diplomatic=diplomatic,
                zh_critical=record.text,
                diplomatic_sha256=sha256_text(diplomatic),
                critical_sha256=sha256_text(record.text),
                patch_ids=record.patch_ids,
            )
        )
    assigned_body_indexes: set[int] = set()
    volume_lookup: dict[str, Volume] = {volume.volume_id: volume for volume in volumes}

    for ordinal, (index, heading_record, start, end, title) in enumerate(
        chapter_markers, start=1
    ):
        applicable = [volume for volume in volume_by_index if volume.record_index < index]
        if not applicable:
            raise PipelineError(
                f"Cannot assign volume to source line {heading_record.source_line}"
            )
        volume = applicable[-1]
        number_seen[start] += 1
        occurrence = number_seen[start]
        body_record_indexes = range(index + 1, next_structural[index])
        assigned_body_indexes.update(
            record_index
            for record_index in body_record_indexes
            if records[record_index].text != ""
        )
        body_records = records[index + 1 : next_structural[index]]
        while body_records and body_records[0].text == "":
            body_records = body_records[1:]
        while body_records and body_records[-1].text == "":
            body_records = body_records[:-1]
        nonblank_body = [record for record in body_records if record.text != ""]
        source_line_end = (
            max(record.source_line for record in nonblank_body)
            if nonblank_body
            else heading_record.source_line
        )
        unit_id = f"SU-{ordinal:06d}"
        unit_paragraphs: list[Paragraph] = []
        for paragraph_ordinal, record in enumerate(nonblank_body, start=1):
            diplomatic = original_lines[record.source_line - 1]
            paragraph = Paragraph(
                paragraph_id=f"{unit_id}-P{paragraph_ordinal:04d}",
                source_unit_id=unit_id,
                ordinal=paragraph_ordinal,
                source_line=record.source_line,
                zh_diplomatic=diplomatic,
                zh_critical=record.text,
                diplomatic_sha256=sha256_text(diplomatic),
                critical_sha256=sha256_text(record.text),
                patch_ids=record.patch_ids,
            )
            unit_paragraphs.append(paragraph)
            paragraphs.append(paragraph)
        flags: list[str] = []
        if end > start:
            heading_kind = "range"
            flags.append("composite-range")
        elif number_frequency[start] > 1:
            heading_kind = "repeated-number"
            flags.append("repeated-declared-number")
        else:
            heading_kind = "normal"
        if not title and end == start:
            flags.append("missing-title")
        critical_block = "\n".join(
            [heading_record.text] + [record.text for record in body_records]
        )
        source_anchor = original_lines[heading_record.source_line - 1]
        units.append(
            SourceUnit(
                source_unit_id=unit_id,
                ordinal=ordinal,
                volume_id=volume.volume_id,
                volume_number=volume.declared_number,
                volume_title_zh=volume.title_zh,
                declared_start=start,
                declared_end=end,
                declared_occurrence=occurrence,
                heading_kind=heading_kind,
                title_zh=title,
                heading_critical=heading_record.text,
                heading_diplomatic=source_anchor,
                source_line_start=heading_record.source_line,
                source_line_end=source_line_end,
                paragraph_count=len(unit_paragraphs),
                character_count=sum(len(p.zh_critical.strip()) for p in unit_paragraphs),
                source_anchor_sha256=sha256_text(source_anchor),
                critical_sha256=sha256_text(critical_block),
                flags=flags,
                patch_ids=list(heading_record.patch_ids),
            )
        )
        volume_lookup[volume.volume_id].unit_count += 1

    last_declared = expected_structure["last_declared_chapter"]
    coverage_counter: Counter[int] = Counter()
    for unit in units:
        coverage_counter.update(range(unit.declared_start, unit.declared_end + 1))
    missing = [number for number in range(1, last_declared + 1) if not coverage_counter[number]]
    repeated = [
        number for number in range(1, last_declared + 1) if coverage_counter[number] > 1
    ]
    out_of_range = sorted(
        number for number in coverage_counter if number < 1 or number > last_declared
    )
    coverage = {
        "first_declared_chapter": min(coverage_counter),
        "last_declared_chapter": max(coverage_counter),
        "missing_declared_numbers_after_range_expansion": missing,
        "repeated_declared_numbers_after_range_expansion": repeated,
        "out_of_range_declared_numbers": out_of_range,
        "logical_number_slots_counting_ranges_and_repeats": sum(coverage_counter.values()),
        "unique_declared_numbers": len(coverage_counter),
    }
    expected_repeated = expected_structure["repeated_declared_numbers"]
    if missing:
        raise PipelineError(f"Critical structure still has missing chapter numbers: {missing}")
    if repeated != expected_repeated:
        raise PipelineError(
            f"Repeated critical chapter numbers differ: expected {expected_repeated}, got {repeated}"
        )
    if out_of_range:
        raise PipelineError(f"Out-of-range chapter numbers: {out_of_range}")
    if units[-1].declared_end != last_declared:
        raise PipelineError(
            f"Last source unit is {units[-1].declared_end}, expected {last_declared}"
        )
    actual_ranges = [
        [unit.declared_start, unit.declared_end]
        for unit in units
        if unit.declared_end > unit.declared_start
    ]
    if actual_ranges != expected_structure["composite_ranges"]:
        raise PipelineError(
            f"Composite ranges differ: expected {expected_structure['composite_ranges']}, "
            f"got {actual_ranges}"
        )
    for previous, current in zip(units, units[1:]):
        advances = current.declared_start == previous.declared_end + 1
        explicit_repeat = (
            previous.declared_start == previous.declared_end
            and current.declared_start == current.declared_end
            and current.declared_start == previous.declared_start
        )
        if not advances and not explicit_repeat:
            raise PipelineError(
                "Chapter sequence is not monotonic at "
                f"{previous.source_unit_id}/{current.source_unit_id}: "
                f"{previous.declared_start}-{previous.declared_end} -> "
                f"{current.declared_start}-{current.declared_end}"
            )
    actual_volume_counts = [volume.unit_count for volume in volumes]
    if actual_volume_counts != expected_structure["volume_unit_counts"]:
        raise PipelineError(
            f"Volume unit counts differ: expected {expected_structure['volume_unit_counts']}, "
            f"got {actual_volume_counts}"
        )
    signature = structure_signature(volumes, units)
    coverage["structure_signature_sha256"] = signature
    coverage["topology_signature_sha256"] = structure_topology_signature(
        volumes, units
    )
    expected_signature = expected_structure.get("structure_signature_sha256")
    if not isinstance(expected_signature, str) or not re.fullmatch(
        r"[A-F0-9]{64}", expected_signature
    ):
        raise PipelineError(
            "project.json expected_structure.structure_signature_sha256 "
            "must be a required uppercase SHA-256"
        )
    if signature != expected_signature:
        raise PipelineError(
            f"Ordered structure signature mismatch: expected {expected_signature}, got {signature}"
        )
    classified_nonblank = set(structural_indexes) | paratext_indexes | assigned_body_indexes
    unassigned_nonblank = [
        (index, record)
        for index, record in enumerate(records)
        if record.text != "" and index not in classified_nonblank
    ]
    if unassigned_nonblank:
        sample = [
            {"source_line": record.source_line, "text": record.text[:80]}
            for _, record in unassigned_nonblank[:5]
        ]
        raise PipelineError(f"Nonblank records escaped classification: {sample}")
    coverage["classified_nonblank_records"] = len(classified_nonblank)
    coverage["unassigned_nonblank_records"] = 0
    return Corpus(
        volumes=volumes,
        units=units,
        paragraphs=paragraphs,
        paratext_paragraphs=paratext_paragraphs,
        coverage=coverage,
    )


def unicode_anomalies(text: str) -> dict[str, int]:
    return {
        "replacement_character": text.count("\ufffd"),
        "nul": text.count("\x00"),
        "zero_width_space": text.count("\u200b"),
        "zero_width_non_joiner": text.count("\u200c"),
        "zero_width_joiner": text.count("\u200d"),
        "word_joiner": text.count("\u2060"),
        "nbsp": text.count("\u00a0"),
        "private_use": sum(1 for char in text if "\ue000" <= char <= "\uf8ff"),
    }


def duplicate_paragraph_stats(paragraphs: Sequence[Paragraph]) -> dict[str, Any]:
    occurrences: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for paragraph in paragraphs:
        normalized = paragraph.zh_critical.strip()
        if len(normalized) >= 20:
            occurrences[normalized].append((paragraph.paragraph_id, paragraph.source_line))
    repeated = [(text, places) for text, places in occurrences.items() if len(places) > 1]
    repeated.sort(key=lambda item: (-len(item[0]), -len(item[1]), item[1][0][1]))
    return {
        "groups": len(repeated),
        "occurrences": sum(len(places) for _, places in repeated),
        "extra_occurrences": sum(len(places) - 1 for _, places in repeated),
        "longest_examples": [
            {
                "characters": len(text),
                "locations": [
                    {"paragraph_id": paragraph_id, "source_line": source_line}
                    for paragraph_id, source_line in places
                ],
            }
            for text, places in repeated[:10]
        ],
    }


def unresolved_pattern_counts(critical_text: str) -> dict[str, int]:
    """Count ledger-routed query strings without embedding literary suspicions in code."""
    ledger_path = ROOT / "data" / "editorial" / "typo-candidates.tsv"
    try:
        with ledger_path.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
    except FileNotFoundError as exc:
        raise PipelineError(f"Required typo candidate ledger is missing: {ledger_path}") from exc
    patterns = {
        row.get("pattern", "").strip()
        for row in rows
        if row.get("status") in {"needs-context", "needs-version"}
        and row.get("pattern", "").strip()
    }
    return {pattern: critical_text.count(pattern) for pattern in sorted(patterns)}


def build_audit(
    source_stats: dict[str, Any],
    critical_bytes: bytes,
    critical_text: str,
    corpus: Corpus,
    patch_log: list[dict[str, Any]],
) -> dict[str, Any]:
    paragraphs = corpus.paragraphs
    unit_sizes = [unit.character_count for unit in corpus.units]
    quote_open = critical_text.count("“")
    quote_close = critical_text.count("”")
    body_texts = [paragraph.zh_critical for paragraph in paragraphs]
    audit = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": source_stats,
        "critical": {
            "sha256": sha256_bytes(critical_bytes),
            "bytes": len(critical_bytes),
            "physical_lines": critical_text.count("\r\n"),
            "characters_including_newlines": len(critical_text),
            "quote_open": quote_open,
            "quote_close": quote_close,
            "quote_balance": quote_open - quote_close,
            "unicode_anomalies": unicode_anomalies(critical_text),
            "body_lines_with_standard_indent": sum(
                1 for text in body_texts if text.startswith("　　")
            ),
            "body_lines_with_four_ascii_spaces": sum(
                1 for text in body_texts if text.startswith("    ")
            ),
        },
        "structure": {
            "volumes": len(corpus.volumes),
            "source_units": len(corpus.units),
            "paragraphs": len(paragraphs),
            "paratext_paragraphs": len(corpus.paratext_paragraphs),
            "volume_unit_counts": {
                volume.volume_id: volume.unit_count for volume in corpus.volumes
            },
            "range_units": [
                {
                    "source_unit_id": unit.source_unit_id,
                    "declared_range": [unit.declared_start, unit.declared_end],
                    "source_line": unit.source_line_start,
                    "paragraphs": unit.paragraph_count,
                    "characters": unit.character_count,
                }
                for unit in corpus.units
                if unit.heading_kind == "range"
            ],
            "repeated_number_units": [
                {
                    "source_unit_id": unit.source_unit_id,
                    "declared_number": unit.declared_start,
                    "occurrence": unit.declared_occurrence,
                    "source_line": unit.source_line_start,
                    "title_zh": unit.title_zh,
                }
                for unit in corpus.units
                if unit.heading_kind == "repeated-number"
            ],
            "missing_title_units": [
                {
                    "source_unit_id": unit.source_unit_id,
                    "declared_number": unit.declared_start,
                    "occurrence": unit.declared_occurrence,
                    "source_line": unit.source_line_start,
                }
                for unit in corpus.units
                if "missing-title" in unit.flags
            ],
            "unit_character_stats": {
                "min": min(unit_sizes),
                "median": int(statistics.median(unit_sizes)),
                "max": max(unit_sizes),
                "mean": round(statistics.fmean(unit_sizes), 2),
            },
            "coverage": corpus.coverage,
        },
        "patches": {
            "approved_patch_records": len(patch_log),
            "applied_occurrences": sum(
                int(item["applied_occurrences"]) for item in patch_log
            ),
            "by_kind": dict(Counter(item["kind"] for item in patch_log)),
        },
        "duplicate_paragraphs": duplicate_paragraph_stats(paragraphs),
        "unresolved_pattern_counts": unresolved_pattern_counts(critical_text),
    }
    return audit


def translation_volume_plan_contract_sha256(path: Path | None = None) -> str:
    """Hash M0's stable coverage contract, excluding derived workload totals."""
    path = path or TRANSLATION_VOLUME_PLAN_PATH
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle, delimiter="\t"))
    except (UnicodeDecodeError, OSError) as exc:
        raise PipelineError("M0 requires a readable translation volume plan") from exc
    if (
        not rows
        or tuple(rows[0]) != TRANSLATION_VOLUME_PLAN_HEADER
        or any(len(row) != len(TRANSLATION_VOLUME_PLAN_HEADER) for row in rows[1:])
    ):
        raise PipelineError("translation volume plan contract schema mismatch")
    contract = [
        {
            key: value
            for key, value in zip(TRANSLATION_VOLUME_PLAN_HEADER, row, strict=True)
            if key != "zh_characters_reference"
        }
        for row in rows[1:]
    ]
    return canonical_payload_sha256(contract)


def m0_foundation_payload(audit: dict[str, Any]) -> dict[str, Any]:
    """Hash the stable M0 foundation without absorbing legitimate M1 edits.

    M0 locks the immutable baseline and the corpus topology/operating contract.
    The critical text and the legacy structure signature are deliberately not
    part of this subject: both include wording that M1 is expected to repair.
    """
    config = load_config()
    structure = audit["structure"]
    coverage = structure["coverage"]
    expected_structure = {
        key: value
        for key, value in config["expected_structure"].items()
        if key != "structure_signature_sha256"
    }
    actual_topology = {
        "ordered_topology_sha256": coverage["topology_signature_sha256"],
        "volumes": structure["volumes"],
        "source_units": structure["source_units"],
        "volume_unit_counts": structure["volume_unit_counts"],
        "range_units": [
            {
                "source_unit_id": row["source_unit_id"],
                "declared_range": row["declared_range"],
                "source_line": row["source_line"],
            }
            for row in structure["range_units"]
        ],
        "repeated_number_units": [
            {
                "source_unit_id": row["source_unit_id"],
                "declared_number": row["declared_number"],
                "occurrence": row["occurrence"],
                "source_line": row["source_line"],
            }
            for row in structure["repeated_number_units"]
        ],
        "declared_chapter_coverage": {
            key: coverage[key]
            for key in (
                "first_declared_chapter",
                "last_declared_chapter",
                "missing_declared_numbers_after_range_expansion",
                "repeated_declared_numbers_after_range_expansion",
                "out_of_range_declared_numbers",
                "logical_number_slots_counting_ranges_and_repeats",
                "unique_declared_numbers",
            )
        },
    }
    payload = {
        "immutable_baseline": {
            "source_path": config["source_path"],
            "expected": config["expected_source"],
            "actual": {
                key: audit["source"][key]
                for key in ("sha256", "bytes", "physical_lines", "crlf_count")
            },
        },
        "expected_topology": expected_structure,
        "actual_topology": actual_topology,
        "project_id": config.get("project_id"),
        "source_language": config.get("source_language"),
        "target_language": config.get("target_language"),
        "use_scope": load_json(ROOT / "data" / "editorial" / "use-scope.json"),
        "source_policy_sha256": sha256_bytes(
            (ROOT / "docs" / "editorial" / "source-policy.md").read_bytes()
        ),
        "codex_governance_sha256": sha256_bytes(
            (ROOT / "docs" / "editorial" / "codex-governance.md").read_bytes()
        ),
        "receipt_contract_sha256": sha256_bytes(
            (ROOT / "data" / "governance" / "schema.md").read_bytes()
        ),
        "milestone_contract_sha256": sha256_bytes(MILESTONE_CONTRACT_PATH.read_bytes()),
        # `zh_characters_reference` is deliberately excluded: it is a derived
        # workload statistic that legitimate M1 spelling repairs can change.
        "volume_plan_contract_sha256": translation_volume_plan_contract_sha256(),
    }
    return payload


def m0_foundation_subject_sha256(audit: dict[str, Any]) -> str:
    return canonical_payload_sha256(m0_foundation_payload(audit))


def resolve_m0_foundation_chain(audit: dict[str, Any], receipts: dict[str, Any]) -> dict[str, Any]:
    """Keep ordinary subject resolution; inherit only one fixed technical delta."""
    subject = m0_foundation_subject_sha256(audit)
    current = resolve_accepted_receipt_scope(
        receipts, stage="M0", scope_id="PROJECT", subject_sha256=subject,
    )
    if current["valid"]:
        return current
    try:
        try:
            from scripts.m2_recovery_successor import m0_operational_compatibility
        except ModuleNotFoundError:
            from m2_recovery_successor import m0_operational_compatibility
        try:
            return m0_operational_compatibility(sys.modules[__name__], audit, receipts)
        except (PipelineError, OSError, KeyError, ValueError):
            if validate_milestone_contract()["milestones"][2]["machine_profile"] != "zh-nomenclature-external-screening-final-v2":
                raise
            try:
                from scripts.m2_recovery_successor import m0_external_route_compatibility
            except ModuleNotFoundError:
                from m2_recovery_successor import m0_external_route_compatibility
            return m0_external_route_compatibility(sys.modules[__name__], audit, receipts)
    except (PipelineError, OSError, KeyError, ValueError) as exc:
        return {**current, "errors": [*current["errors"], str(exc)]}


def audit_markdown(audit: dict[str, Any]) -> str:
    source = audit["source"]
    critical = audit["critical"]
    structure = audit["structure"]
    patches = audit["patches"]
    duplicate = audit["duplicate_paragraphs"]
    translation_qa = audit.get("translation_qa", {})
    chinese_alignment = audit.get("chinese_alignment", {})
    nomenclature = audit.get("nomenclature", {})
    m2_nomenclature = audit.get("m2_nomenclature", nomenclature)
    coverage = structure["coverage"]
    lines = [
        "# 中文底本自动审计报告",
        "",
        f"生成时间：{audit['generated_at']}",
        "",
        "## 结论",
        "",
        f"不可变基线校验通过：`{source['sha256']}`，{source['bytes']:,} 字节，"
        f"{source['physical_lines']:,} 个 CRLF 物理行。",
        f"修订层成功重建：`{critical['sha256']}`；应用 {patches['approved_patch_records']} 条补丁记录、"
        f"{patches['applied_occurrences']} 个精确替换实例。",
        f"结构解析为 {structure['volumes']} 卷、{structure['source_units']:,} 个物理章节单元、"
        f"{structure['paragraphs']:,} 个非空正文段落，另有 "
        f"{structure['paratext_paragraphs']} 个显式前置文本段落。",
        "",
        "## 结构",
        "",
        f"- 显示章号覆盖：{coverage['first_declared_chapter']}–{coverage['last_declared_chapter']}。",
        f"- 范围展开后缺号：`{coverage['missing_declared_numbers_after_range_expansion']}`。",
          f"- 保留的重复号：`{coverage['repeated_declared_numbers_after_range_expansion']}`。",
          f"- 按范围展开并计入本地重号的逻辑号位："
          f"{coverage['logical_number_slots_counting_ranges_and_repeats']:,}；"
          "该数值不是平台章数或物理单元数。",
        f"- 范围章单元：{len(structure['range_units'])}；无题单元：{len(structure['missing_title_units'])}。",
        f"- 各卷物理单元数：`{list(structure['volume_unit_counts'].values())}`。",
        "",
          "范围章仍按一个物理单元处理；重复显示号以不同 `source_unit_id` 保留。",
        "",
        "## 编码与标点",
        "",
        f"- 修订层开/闭双引号：{critical['quote_open']}/{critical['quote_close']}，"
        f"净差 {critical['quote_balance']}。",
        f"- 四个 ASCII 空格正文缩进残留：{critical['body_lines_with_four_ascii_spaces']}。",
          f"- Unicode 异常：`{critical['unicode_anomalies']}`。",
          "",
          "## 译文对齐层",
          "",
          f"- 已登记译文单元：{translation_qa.get('translation_files', 0)}。",
          f"- 书名/简介/卷题元数据译层："
          f"{'已登记' if translation_qa.get('metadata', {}).get('present') else '尚未启动'}。",
          f"- 源哈希、状态与段落覆盖校验："
          f"{'通过' if translation_qa.get('valid') else '未通过'}。",
          f"- 错误/警告：{len(translation_qa.get('errors', []))}/"
          f"{len(translation_qa.get('warnings', []))}。",
          "",
          "## 中文全文对齐与校勘",
          "",
          f"- 账本结构：{'有效' if chinese_alignment.get('valid') else '无效'}。",
          f"- 翻译前覆盖："
          f"{chinese_alignment.get('final_scope_count', 0):,}/"
          f"{chinese_alignment.get('scope_total', 0):,} 个范围完成 Codex 三任务裁定或留疑裁定。",
          f"- 已进入 Codex 校勘流程："
          f"{chinese_alignment.get('reviewed_scope_count', 0):,}。",
          f"- 完整阶段状态："
          f"{'完成' if chinese_alignment.get('complete_for_translation') else '未完成'}。",
          "",
          "## 名词考据与英译命名设计",
          "",
          f"- 全阶段名词表数据契约：{'有效' if nomenclature.get('valid') else '无效'}；"
          f"登记对象 {nomenclature.get('item_count', 0):,}。",
          f"- N0–N1 中文名词考据："
          f"{'完成' if m2_nomenclature.get('chinese_research_complete') else '未完成'}。",
          f"- N2–N4 英译命名设计："
          f"{'完成' if nomenclature.get('english_naming_complete') else '未完成'}。",
          "",
          "## 重复与待 Codex 复核",
        "",
        f"长度不少于 20 字的完全重复段落：{duplicate['groups']} 组、"
        f"{duplicate['extra_occurrences']} 个额外出现；仅报告，不自动去重。",
        "",
        "未决固定模式计数：",
        "",
    ]
    for pattern, count in audit["unresolved_pattern_counts"].items():
        lines.append(f"- `{pattern}`：{count}")
    lines.extend(
        [
            "",
            "## 当前判断",
            "",
            "机器层已达到可重复、可检索、可对齐；中文全文校勘与名词中文溯源必须先各自完整完成，随后才进入代表性试译、风格定稿与交付用途确认。正式全面翻译闸门尚未通过。",
            "",
        ]
    )
    return "\n".join(lines)


def _corpus_search_code_fingerprint(source: str | None = None) -> str:
    # Deliberately static, not a dependency resolver. When these functions gain a
    # local helper, constant, input file or config key, extend this list / the
    # input projection below and the isolated freshness tests together. Hash AST
    # without locations so unrelated English code/line shifts do not invalidate it.
    names = {
        "CN_DIGITS", "CN_UNITS", "NUMERAL_CHARS", "VOLUME_RE", "CHAPTER_RE",
        "HAN_RE", "ISSUE_HEADER", "PipelineError", "LineRecord", "Volume", "SourceUnit",
        "Paragraph", "Corpus", "sha256_bytes", "sha256_text", "load_json",
        "load_config", "read_and_validate_baseline", "validate_baseline_manifest",
        "validate_patch_ledger", "apply_patches", "parse_numeral",
        "parse_volume_heading", "parse_chapter_heading", "segment_corpus",
        "structure_signature", "structure_topology_signature", "create_sqlite_index",
        "inspect_search_index", "_corpus_search_code_fingerprint",
        "corpus_search_input_fingerprint", "ensure_corpus_search_index",
        "_corpus_search_index_matches",
    }
    tree = ast.parse(source if source is not None else Path(__file__).read_text(encoding="utf-8"))
    selected = {}
    for node in tree.body:
        node_names = [node.name] if isinstance(node, (ast.FunctionDef, ast.ClassDef)) else [
            target.id for target in getattr(node, "targets", []) if isinstance(target, ast.Name)
        ]
        for name in names.intersection(node_names):
            selected[name] = ast.dump(node, include_attributes=False)
    if set(selected) != names:
        raise PipelineError(f"Chinese search code lock is incomplete: {sorted(names - set(selected))}")
    return sha256_text(json.dumps(selected, sort_keys=True, ensure_ascii=False))


def corpus_search_input_fingerprint(config: dict[str, Any]) -> str:
    """Lock only Chinese preparation inputs, never literary/governance state."""
    config_keys = ("source_path", "patches_path", "cleaning_log_path", "expected_source", "expected_structure")
    paths = (config["source_path"], config["patches_path"], config["cleaning_log_path"],
             "data/source/baseline.json", "data/editorial/issues.tsv")
    payload = {
        "schema_version": 1,
        "config": {key: config[key] for key in config_keys},
        "files": {value: sha256_bytes((ROOT / value).read_bytes()) for value in paths},
        "code": _corpus_search_code_fingerprint(),
    }
    return sha256_text(json.dumps(payload, ensure_ascii=False, sort_keys=True))


def _corpus_search_index_matches(path: Path, fingerprint: str) -> bool:
    try:
        with closing(sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)) as connection:
            metadata = dict(connection.execute("SELECT key, value FROM metadata"))
        if metadata.get("corpus_input_fingerprint") != fingerprint:
            return False  # Legacy indexes upgrade once through source-only preparation.
        if not re.fullmatch(r"[A-F0-9]{64}", metadata.get("critical_sha256", "")):
            return False
        return bool(inspect_search_index(
            path, expected_input_fingerprint=metadata.get("input_fingerprint"),
            expected_critical_sha256=metadata["critical_sha256"],
            expected_source_units=int(metadata["source_units"]),
            expected_paragraphs=int(metadata["paragraphs"]),
            expected_search_documents=int(metadata["search_documents"]),
        )["valid"])
    except (OSError, sqlite3.Error, KeyError, ValueError):
        return False


def ensure_corpus_search_index(config: dict[str, Any]) -> Path:
    """Prepare only the Chinese search index; do not write reports or acceptance."""
    path = ROOT / config["build_dir"] / "corpus.sqlite3"
    fingerprint = corpus_search_input_fingerprint(config)
    if _corpus_search_index_matches(path, fingerprint):
        return path
    validate_baseline_manifest(config)
    _, _, lines, stats = read_and_validate_baseline(config)
    records, _ = apply_patches(lines, config)
    corpus = segment_corpus(records, lines, config)
    critical = sha256_text("\r\n".join(record.text for record in records) + "\r\n")
    # Never reuse the old whole-project fingerprint: source-only work does not
    # certify full QA, and build_is_fresh must continue to reject that claim.
    marker = "source-only:" + fingerprint

    def before_publish(candidate: Path) -> None:
        if corpus_search_input_fingerprint(load_config()) != fingerprint:
            raise PipelineError("Chinese search inputs changed during index preparation")
        report = inspect_search_index(
            candidate, expected_input_fingerprint=marker, expected_critical_sha256=critical,
            expected_source_units=len(corpus.units), expected_paragraphs=len(corpus.paragraphs),
            expected_search_documents=(len(corpus.paratext_paragraphs) + len(corpus.volumes)
                                       + len(corpus.units) + len(corpus.paragraphs)),
        )
        if not report["valid"]:
            raise PipelineError(f"New Chinese search index failed verification: {report['errors']}")

    create_sqlite_index(
        path, corpus, {"source": stats, "generated_at": datetime.now().astimezone().isoformat()},
        critical, marker, corpus_input_fingerprint=fingerprint, before_publish=before_publish,
    )
    return path


def create_sqlite_index(
    path: Path,
    corpus: Corpus,
    audit: dict[str, Any],
    critical_sha256: str,
    input_fingerprint: str,
    *,
    corpus_input_fingerprint: str | None = None,
    before_publish: Callable[[Path], None] | None = None,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    os.close(fd)
    temp_path = Path(temp_name)
    connection: sqlite3.Connection | None = None
    expected_search_documents = (
        len(corpus.paratext_paragraphs)
        + len(corpus.volumes)
        + len(corpus.units)
        + len(corpus.paragraphs)
    )
    try:
        connection = sqlite3.connect(temp_path)
        connection.executescript(
            """
            PRAGMA journal_mode=OFF;
            PRAGMA synchronous=OFF;
            CREATE TABLE metadata (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE volumes (
                volume_id TEXT PRIMARY KEY,
                ordinal INTEGER NOT NULL,
                declared_number INTEGER NOT NULL,
                title_zh TEXT NOT NULL,
                heading_critical TEXT NOT NULL,
                source_line INTEGER NOT NULL,
                unit_count INTEGER NOT NULL
            );
            CREATE TABLE source_units (
                source_unit_id TEXT PRIMARY KEY,
                ordinal INTEGER NOT NULL,
                volume_id TEXT NOT NULL,
                declared_start INTEGER NOT NULL,
                declared_end INTEGER NOT NULL,
                declared_occurrence INTEGER NOT NULL,
                heading_kind TEXT NOT NULL,
                title_zh TEXT NOT NULL,
                heading_critical TEXT NOT NULL,
                source_line_start INTEGER NOT NULL,
                source_line_end INTEGER NOT NULL,
                paragraph_count INTEGER NOT NULL,
                character_count INTEGER NOT NULL,
                critical_sha256 TEXT NOT NULL,
                flags_json TEXT NOT NULL,
                FOREIGN KEY(volume_id) REFERENCES volumes(volume_id)
            );
            CREATE TABLE paragraphs (
                paragraph_id TEXT PRIMARY KEY,
                source_unit_id TEXT NOT NULL,
                ordinal INTEGER NOT NULL,
                source_line INTEGER NOT NULL,
                zh_diplomatic TEXT NOT NULL,
                zh_critical TEXT NOT NULL,
                diplomatic_sha256 TEXT NOT NULL,
                critical_sha256 TEXT NOT NULL,
                patch_ids_json TEXT NOT NULL,
                FOREIGN KEY(source_unit_id) REFERENCES source_units(source_unit_id)
            );
            CREATE INDEX paragraphs_source_line_idx ON paragraphs(source_line);
            CREATE INDEX paragraphs_unit_idx ON paragraphs(source_unit_id, ordinal);
            CREATE INDEX units_declared_idx ON source_units(declared_start, declared_occurrence);
            CREATE TABLE search_documents (
                document_id TEXT PRIMARY KEY,
                kind TEXT NOT NULL,
                stable_id TEXT NOT NULL,
                source_unit_id TEXT,
                volume_id TEXT,
                source_line INTEGER NOT NULL,
                text_critical TEXT NOT NULL
            );
            CREATE INDEX search_documents_kind_idx ON search_documents(kind);
            CREATE INDEX search_documents_line_idx ON search_documents(source_line);
            CREATE VIRTUAL TABLE search_fts USING fts5(
                document_id UNINDEXED,
                text_critical,
                tokenize='trigram'
            );
            """
        )
        connection.executemany(
            "INSERT INTO metadata(key, value) VALUES (?, ?)",
            [
                ("source_sha256", audit["source"]["sha256"]),
                ("critical_sha256", critical_sha256),
                ("input_fingerprint", input_fingerprint),
                ("corpus_input_fingerprint", corpus_input_fingerprint or ""),
                ("source_units", str(len(corpus.units))),
                ("paragraphs", str(len(corpus.paragraphs))),
                ("paratext_paragraphs", str(len(corpus.paratext_paragraphs))),
                ("search_documents", str(expected_search_documents)),
                ("generated_at", audit["generated_at"]),
            ],
        )
        connection.executemany(
            """
            INSERT INTO volumes(
                volume_id, ordinal, declared_number, title_zh,
                heading_critical, source_line, unit_count
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    volume.volume_id,
                    volume.ordinal,
                    volume.declared_number,
                    volume.title_zh,
                    volume.heading_critical,
                    volume.source_line,
                    volume.unit_count,
                )
                for volume in corpus.volumes
            ],
        )
        connection.executemany(
            """
            INSERT INTO source_units(
                source_unit_id, ordinal, volume_id, declared_start, declared_end,
                declared_occurrence, heading_kind, title_zh, heading_critical,
                source_line_start, source_line_end, paragraph_count,
                character_count, critical_sha256, flags_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    unit.source_unit_id,
                    unit.ordinal,
                    unit.volume_id,
                    unit.declared_start,
                    unit.declared_end,
                    unit.declared_occurrence,
                    unit.heading_kind,
                    unit.title_zh,
                    unit.heading_critical,
                    unit.source_line_start,
                    unit.source_line_end,
                    unit.paragraph_count,
                    unit.character_count,
                    unit.critical_sha256,
                    json.dumps(unit.flags, ensure_ascii=False),
                )
                for unit in corpus.units
            ],
        )
        paragraph_rows = [
            (
                paragraph.paragraph_id,
                paragraph.source_unit_id,
                paragraph.ordinal,
                paragraph.source_line,
                paragraph.zh_diplomatic,
                paragraph.zh_critical,
                paragraph.diplomatic_sha256,
                paragraph.critical_sha256,
                json.dumps(paragraph.patch_ids, ensure_ascii=False),
            )
            for paragraph in corpus.paragraphs
        ]
        connection.executemany(
            """
            INSERT INTO paragraphs(
                paragraph_id, source_unit_id, ordinal, source_line,
                zh_diplomatic, zh_critical, diplomatic_sha256,
                critical_sha256, patch_ids_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            paragraph_rows,
        )
        unit_by_id = {unit.source_unit_id: unit for unit in corpus.units}
        search_rows: list[tuple[str, str, str, str | None, str | None, int, str]] = []
        search_rows.extend(
            (
                paragraph.paragraph_id,
                "paratext",
                paragraph.paragraph_id,
                None,
                None,
                paragraph.source_line,
                paragraph.zh_critical,
            )
            for paragraph in corpus.paratext_paragraphs
        )
        search_rows.extend(
            (
                f"{volume.volume_id}-H",
                "volume-heading",
                volume.volume_id,
                None,
                volume.volume_id,
                volume.source_line,
                volume.heading_critical,
            )
            for volume in corpus.volumes
        )
        search_rows.extend(
            (
                f"{unit.source_unit_id}-H",
                "chapter-heading",
                unit.source_unit_id,
                unit.source_unit_id,
                unit.volume_id,
                unit.source_line_start,
                unit.heading_critical,
            )
            for unit in corpus.units
        )
        search_rows.extend(
            (
                paragraph.paragraph_id,
                "paragraph",
                paragraph.paragraph_id,
                paragraph.source_unit_id,
                unit_by_id[paragraph.source_unit_id].volume_id,
                paragraph.source_line,
                paragraph.zh_critical,
            )
            for paragraph in corpus.paragraphs
        )
        connection.executemany(
            """
            INSERT INTO search_documents(
                document_id, kind, stable_id, source_unit_id, volume_id,
                source_line, text_critical
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            search_rows,
        )
        connection.executemany(
            "INSERT INTO search_fts(document_id, text_critical) VALUES (?, ?)",
            [(row[0], row[6]) for row in search_rows],
        )
        if len(search_rows) != expected_search_documents:
            raise PipelineError(
                "Internal search-document count differs from the declared metadata"
            )
        connection.commit()
        connection.execute("PRAGMA optimize")
        connection.close()
        connection = None
        if before_publish is not None:
            before_publish(temp_path)
        os.replace(temp_path, path)
    except Exception:
        if connection is not None:
            try:
                connection.rollback()
            finally:
                connection.close()
        try:
            temp_path.unlink()
        except FileNotFoundError:
            pass
        raise


def inspect_search_index(
    path: Path,
    *,
    expected_input_fingerprint: str | None,
    expected_critical_sha256: str | None,
    expected_source_units: int | None,
    expected_paragraphs: int | None,
    expected_search_documents: int | None,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    connection: sqlite3.Connection | None = None
    metadata: dict[str, str] = {}
    counts: dict[str, int] = {}
    try:
        connection = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
        quick_check = connection.execute("PRAGMA quick_check").fetchone()[0]
        if quick_check != "ok":
            errors.append(f"SQLite quick_check returned {quick_check!r}")
        foreign_key_errors = connection.execute("PRAGMA foreign_key_check").fetchall()
        if foreign_key_errors:
            errors.append(f"SQLite foreign_key_check returned {len(foreign_key_errors)} rows")
        metadata = dict(connection.execute("SELECT key, value FROM metadata").fetchall())
        counts = {
            "source_units": connection.execute(
                "SELECT count(*) FROM source_units"
            ).fetchone()[0],
            "paragraphs": connection.execute(
                "SELECT count(*) FROM paragraphs"
            ).fetchone()[0],
            "search_documents": connection.execute(
                "SELECT count(*) FROM search_documents"
            ).fetchone()[0],
            "search_fts": connection.execute(
                "SELECT count(*) FROM search_fts"
            ).fetchone()[0],
        }
    except (OSError, sqlite3.Error) as exc:
        errors.append(f"Search index cannot be validated: {exc}")
    finally:
        if connection is not None:
            connection.close()

    expected_pairs = {
        "input_fingerprint": expected_input_fingerprint,
        "critical_sha256": expected_critical_sha256,
        "source_units": expected_source_units,
        "paragraphs": expected_paragraphs,
        "search_documents": expected_search_documents,
    }
    for key, expected in expected_pairs.items():
        if expected is None:
            errors.append(f"Expected search-index value is missing: {key}")
            continue
        if metadata.get(key) != str(expected):
            errors.append(
                f"Search-index metadata mismatch for {key}: "
                f"expected {expected!r}, got {metadata.get(key)!r}"
            )
    for key in ("source_units", "paragraphs", "search_documents"):
        if key in counts and metadata.get(key) != str(counts[key]):
            errors.append(
                f"Search-index row count mismatch for {key}: "
                f"metadata={metadata.get(key)!r}, rows={counts[key]}"
            )
    if counts.get("search_documents") != counts.get("search_fts"):
        errors.append(
            "Search FTS row count differs from the searchable-document row count"
        )
    return {
        "valid": not errors,
        "path": str(path),
        "metadata": metadata,
        "counts": counts,
        "errors": errors,
    }


def validate_translation_units(
    corpus: Corpus,
    *,
    translation_dir: Path = TRANSLATION_DIR,
    status_path: Path = ALIGNMENT_STATUS_PATH,
    pilot_entry_authorized: bool = True,
    formal_entry_authorized: bool = True,
) -> dict[str, Any]:
    """Validate target-unit identity, source hashes, and paragraph coverage.

    Drafts may be partial. Review and approved units must cover every source
    paragraph at least once. Repeating a source paragraph across target
    segments is allowed for explicit one-to-many alignment.
    """
    unit_by_id = {unit.source_unit_id: unit for unit in corpus.units}
    paragraph_ids_by_unit: dict[str, set[str]] = defaultdict(set)
    paragraph_order: dict[str, int] = {}
    for paragraph in corpus.paragraphs:
        paragraph_ids_by_unit[paragraph.source_unit_id].add(paragraph.paragraph_id)
        paragraph_order[paragraph.paragraph_id] = paragraph.ordinal

    errors: list[str] = []
    warnings: list[str] = []
    file_summaries: list[dict[str, Any]] = []
    seen_units: set[str] = set()
    file_documents: dict[str, dict[str, Any]] = {}
    translation_dir.mkdir(parents=True, exist_ok=True)

    for path in sorted(translation_dir.glob("*.json")):
        try:
            document = load_json(path)
        except PipelineError as exc:
            errors.append(str(exc))
            continue
        source_unit_id = document.get("source_unit_id")
        status = document.get("status")
        segments = document.get("segments")
        prefix = path.name
        extra_keys = sorted(set(document) - TRANSLATION_TOP_LEVEL_KEYS)
        missing_keys = sorted(TRANSLATION_REQUIRED_KEYS - set(document))
        if missing_keys:
            errors.append(f"{prefix}: missing required properties {missing_keys}")
        if extra_keys:
            errors.append(f"{prefix}: additional top-level properties {extra_keys}")
        for string_key in ("chapter_title_en", "notes"):
            if string_key in document and not isinstance(document[string_key], str):
                errors.append(f"{prefix}: {string_key} must be a string")
        if document.get("schema_version") != 1:
            errors.append(f"{prefix}: schema_version must be 1")
        if not isinstance(source_unit_id, str) or source_unit_id not in unit_by_id:
            errors.append(f"{prefix}: unknown source_unit_id {source_unit_id!r}")
            continue
        if path.stem != source_unit_id:
            errors.append(f"{prefix}: filename must be {source_unit_id}.json")
        if source_unit_id in seen_units:
            errors.append(f"{prefix}: duplicate translation unit {source_unit_id}")
        seen_units.add(source_unit_id)
        file_documents[source_unit_id] = document
        unit = unit_by_id[source_unit_id]
        source_hash = document.get("source_critical_sha256")
        if source_hash != unit.critical_sha256:
            errors.append(
                f"{prefix}: stale source hash {source_hash!r}; expected {unit.critical_sha256}"
            )
        if status not in TRANSLATION_STATUSES:
            errors.append(f"{prefix}: invalid status {status!r}")
        elif status == "pilot-draft" and not pilot_entry_authorized:
            errors.append(f"{prefix}: pilot translation is forbidden before M3 acceptance")
        elif status in {"draft", "review", "approved"} and not formal_entry_authorized:
            errors.append(f"{prefix}: formal translation is forbidden before M4 acceptance")
        if not isinstance(segments, list):
            errors.append(f"{prefix}: segments must be an array")
            continue

        expected_paragraphs = paragraph_ids_by_unit[source_unit_id]
        covered: set[str] = set()
        target_ids: set[str] = set()
        previous_source_ordinal = -1
        nonempty_english_segments = 0
        empty_english_segments = 0
        for index, segment in enumerate(segments, start=1):
            segment_prefix = f"{prefix} segment {index}"
            if not isinstance(segment, dict):
                errors.append(f"{segment_prefix}: must be an object")
                continue
            extra_segment_keys = sorted(set(segment) - TRANSLATION_SEGMENT_KEYS)
            missing_segment_keys = sorted(
                TRANSLATION_SEGMENT_REQUIRED_KEYS - set(segment)
            )
            if missing_segment_keys:
                errors.append(
                    f"{segment_prefix}: missing required properties {missing_segment_keys}"
                )
            if extra_segment_keys:
                errors.append(
                    f"{segment_prefix}: additional properties {extra_segment_keys}"
                )
            target_id = segment.get("target_segment_id")
            source_ids = segment.get("source_paragraph_ids")
            english = segment.get("en")
            if not isinstance(english, str):
                errors.append(f"{segment_prefix}: en must be a string")
                empty_english_segments += 1
            elif english.strip():
                nonempty_english_segments += 1
            else:
                empty_english_segments += 1
            if "notes" in segment and not isinstance(segment["notes"], str):
                errors.append(f"{segment_prefix}: notes must be a string")
            expected_target_id = f"{source_unit_id}-T{index:04d}"
            if target_id != expected_target_id:
                errors.append(
                    f"{segment_prefix}: target_segment_id must be {expected_target_id}"
                )
            elif target_id in target_ids:
                errors.append(f"{segment_prefix}: duplicate target_segment_id {target_id}")
            else:
                target_ids.add(target_id)
            if not isinstance(source_ids, list) or not source_ids or not all(
                isinstance(value, str) for value in source_ids
            ):
                errors.append(f"{segment_prefix}: source_paragraph_ids must be non-empty strings")
                continue
            if len(source_ids) != len(set(source_ids)):
                errors.append(f"{segment_prefix}: duplicate source paragraph IDs")
            if source_ids != sorted(source_ids, key=lambda value: paragraph_order.get(value, sys.maxsize)):
                errors.append(f"{segment_prefix}: source paragraph IDs are out of order")
            unknown = sorted(set(source_ids) - expected_paragraphs)
            if unknown:
                errors.append(f"{segment_prefix}: unknown source paragraphs {unknown}")
            known_ordinals = [
                paragraph_order[value]
                for value in source_ids
                if value in expected_paragraphs
            ]
            if known_ordinals and min(known_ordinals) < previous_source_ordinal:
                errors.append(
                    f"{segment_prefix}: source alignment moves backward across segments"
                )
            if known_ordinals:
                previous_source_ordinal = max(
                    previous_source_ordinal, max(known_ordinals)
                )
            covered.update(source_ids)
            if status in {"review", "approved"} and (
                not isinstance(english, str) or not english.strip()
            ):
                errors.append(f"{segment_prefix}: reviewed text cannot be empty")

        missing = sorted(expected_paragraphs - covered)
        if status in {"review", "approved"} and missing:
            errors.append(
                f"{prefix}: {status} unit omits {len(missing)} source paragraphs"
            )
        elif status in {"pilot-draft", "draft"} and missing:
            warnings.append(f"{prefix}: partial draft; {len(missing)} paragraphs remain")
        if status in {"review", "approved"} and unit.title_zh and not str(
            document.get("chapter_title_en", "")
        ).strip():
            errors.append(
                f"{prefix}: {status} unit with a Chinese title requires chapter_title_en"
            )
        file_summaries.append(
            {
                "source_unit_id": source_unit_id,
                "status": status,
                "segments": len(segments),
                "source_paragraphs_covered": len(covered & expected_paragraphs),
                "source_paragraphs_total": len(expected_paragraphs),
                "complete_source_coverage": not missing,
                "nonempty_english_segments": nonempty_english_segments,
                "empty_english_segments": empty_english_segments,
                "title_translated": bool(
                    not unit.title_zh
                    or str(document.get("chapter_title_en", "")).strip()
                ),
            }
        )

    if status_path.exists():
        with status_path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            expected_header = (
                "source_unit_id",
                "volume_id",
                "declared_chapter",
                "translation_status",
                "source_critical_sha256",
                "updated_at",
                "notes",
            )
            actual_header = tuple(reader.fieldnames or ())
            if actual_header != expected_header:
                errors.append(
                    f"{status_path.name}: header mismatch; expected "
                    f"{list(expected_header)}, got {list(actual_header)}"
                )
            else:
                status_units: set[str] = set()
                for row_number, row in enumerate(reader, start=2):
                    source_unit_id = row["source_unit_id"]
                    if not source_unit_id:
                        continue
                    if source_unit_id in status_units:
                        errors.append(
                            f"{status_path.name}:{row_number}: duplicate {source_unit_id}"
                        )
                    status_units.add(source_unit_id)
                    unit = unit_by_id.get(source_unit_id)
                    if unit is None:
                        errors.append(
                            f"{status_path.name}:{row_number}: unknown {source_unit_id}"
                        )
                    elif row["source_critical_sha256"] != unit.critical_sha256:
                        errors.append(
                            f"{status_path.name}:{row_number}: stale source hash"
                        )
                    if row["translation_status"] not in TRANSLATION_STATUSES:
                        errors.append(
                            f"{status_path.name}:{row_number}: invalid status "
                            f"{row['translation_status']!r}"
                        )
                    document = file_documents.get(source_unit_id)
                    if document is None:
                        errors.append(
                            f"{status_path.name}:{row_number}: status row has no translation file"
                        )
                    else:
                        if row["translation_status"] != document.get("status"):
                            errors.append(
                                f"{status_path.name}:{row_number}: status disagrees with translation file"
                            )
                        if row["source_critical_sha256"] != document.get(
                            "source_critical_sha256"
                        ):
                            errors.append(
                                f"{status_path.name}:{row_number}: hash disagrees with translation file"
                            )
                        if row["volume_id"] != unit.volume_id:
                            errors.append(
                                f"{status_path.name}:{row_number}: volume_id disagrees with source unit"
                            )
                        declared_label = (
                            str(unit.declared_start)
                            if unit.declared_start == unit.declared_end
                            else f"{unit.declared_start}-{unit.declared_end}"
                        )
                        if unit.declared_occurrence > 1:
                            declared_label += f"#{unit.declared_occurrence}"
                        if row["declared_chapter"] != declared_label:
                            errors.append(
                                f"{status_path.name}:{row_number}: declared_chapter disagrees with source unit"
                            )
                        if row["updated_at"]:
                            try:
                                datetime.fromisoformat(
                                    row["updated_at"].replace("Z", "+00:00")
                                )
                            except ValueError:
                                errors.append(
                                    f"{status_path.name}:{row_number}: updated_at is not ISO-8601"
                                )
                missing_status_rows = sorted(seen_units - status_units)
                if missing_status_rows:
                    errors.append(
                        f"{status_path.name}: translation files lack status rows "
                        f"{missing_status_rows}"
                    )
    elif seen_units:
        errors.append(f"{status_path.name}: required when translation files exist")

    return {
        "valid": not errors,
        "translation_files": len(file_summaries),
        "status_counts": dict(Counter(row["status"] for row in file_summaries)),
        "files": file_summaries,
        "errors": errors,
        "warnings": warnings,
    }


def build_metadata_source(corpus: Corpus) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    items.extend(
        {
            "source_id": paragraph.paragraph_id,
            "kind": "paratext",
            "source_line": paragraph.source_line,
            "zh_critical": paragraph.zh_critical,
            "critical_sha256": paragraph.critical_sha256,
        }
        for paragraph in corpus.paratext_paragraphs
    )
    items.extend(
        {
            "source_id": f"{volume.volume_id}-H",
            "kind": "volume-heading",
            "source_line": volume.source_line,
            "zh_critical": volume.heading_critical,
            "critical_sha256": sha256_text(volume.heading_critical),
        }
        for volume in corpus.volumes
    )
    items.sort(key=lambda item: (item["source_line"], item["source_id"]))
    source_hash = sha256_text(
        json.dumps(items, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    )
    return {
        "schema_version": 1,
        "source_metadata_sha256": source_hash,
        "items": items,
    }


def validate_metadata_translation(
    metadata_source: dict[str, Any],
    *,
    translation_path: Path = METADATA_TRANSLATION_PATH,
    pilot_entry_authorized: bool = True,
    formal_entry_authorized: bool = True,
) -> dict[str, Any]:
    if not translation_path.exists():
        return {
            "valid": True,
            "present": False,
            "status": None,
            "source_items_covered": 0,
            "source_items_total": len(metadata_source["items"]),
            "complete_source_coverage": False,
            "empty_english_segments": 0,
            "errors": [],
            "warnings": [],
        }
    errors: list[str] = []
    warnings: list[str] = []
    document = load_json(translation_path)
    allowed_keys = {
        "schema_version",
        "metadata_translation_id",
        "source_metadata_sha256",
        "status",
        "segments",
        "notes",
    }
    required_keys = allowed_keys - {"notes"}
    extra = sorted(set(document) - allowed_keys)
    missing = sorted(required_keys - set(document))
    if extra:
        errors.append(f"metadata.json: additional properties {extra}")
    if missing:
        errors.append(f"metadata.json: missing required properties {missing}")
    if document.get("schema_version") != 1:
        errors.append("metadata.json: schema_version must be 1")
    if document.get("metadata_translation_id") != "META-EN-0001":
        errors.append("metadata.json: metadata_translation_id must be META-EN-0001")
    if document.get("source_metadata_sha256") != metadata_source["source_metadata_sha256"]:
        errors.append("metadata.json: stale source_metadata_sha256")
    status = document.get("status")
    if status not in TRANSLATION_STATUSES:
        errors.append(f"metadata.json: invalid status {status!r}")
    elif status == "pilot-draft" and not pilot_entry_authorized:
        errors.append("metadata.json: pilot translation is forbidden before M3 acceptance")
    elif status in {"draft", "review", "approved"} and not formal_entry_authorized:
        errors.append("metadata.json: formal translation is forbidden before M4 acceptance")
    for key in ("notes",):
        if key in document and not isinstance(document[key], str):
            errors.append(f"metadata.json: {key} must be a string")
    segments = document.get("segments")
    if not isinstance(segments, list):
        errors.append("metadata.json: segments must be an array")
        segments = []
    source_items = metadata_source["items"]
    expected_ids = [item["source_id"] for item in source_items]
    source_order = {source_id: index for index, source_id in enumerate(expected_ids)}
    covered: set[str] = set()
    previous_ordinal = -1
    empty_english_segments = 0
    for index, segment in enumerate(segments, start=1):
        prefix = f"metadata.json segment {index}"
        if not isinstance(segment, dict):
            errors.append(f"{prefix}: must be an object")
            continue
        allowed_segment = {"target_segment_id", "source_ids", "en", "notes"}
        required_segment = {"target_segment_id", "source_ids", "en"}
        if set(segment) - allowed_segment:
            errors.append(
                f"{prefix}: additional properties {sorted(set(segment) - allowed_segment)}"
            )
        if required_segment - set(segment):
            errors.append(
                f"{prefix}: missing required properties {sorted(required_segment - set(segment))}"
            )
        expected_target = f"META-EN-T{index:04d}"
        if segment.get("target_segment_id") != expected_target:
            errors.append(f"{prefix}: target_segment_id must be {expected_target}")
        source_ids = segment.get("source_ids")
        if not isinstance(source_ids, list) or not source_ids or not all(
            isinstance(value, str) for value in source_ids
        ):
            errors.append(f"{prefix}: source_ids must be non-empty strings")
            continue
        if len(source_ids) != len(set(source_ids)):
            errors.append(f"{prefix}: duplicate source_ids")
        unknown = sorted(set(source_ids) - set(expected_ids))
        if unknown:
            errors.append(f"{prefix}: unknown source_ids {unknown}")
        ordinals = [source_order[value] for value in source_ids if value in source_order]
        if ordinals != sorted(ordinals):
            errors.append(f"{prefix}: source_ids are out of order")
        if ordinals and min(ordinals) < previous_ordinal:
            errors.append(f"{prefix}: source alignment moves backward")
        if ordinals:
            previous_ordinal = max(previous_ordinal, max(ordinals))
        covered.update(value for value in source_ids if value in source_order)
        if not isinstance(segment.get("en"), str):
            errors.append(f"{prefix}: en must be a string")
            empty_english_segments += 1
        elif not segment["en"].strip():
            empty_english_segments += 1
            if status in {"review", "approved"}:
                errors.append(f"{prefix}: reviewed text cannot be empty")
        if "notes" in segment and not isinstance(segment["notes"], str):
            errors.append(f"{prefix}: notes must be a string")
    omitted = set(expected_ids) - covered
    if status in {"review", "approved"} and omitted:
        errors.append(f"metadata.json: {status} metadata omits {len(omitted)} source items")
    elif status in {"pilot-draft", "draft"} and omitted:
        warnings.append(f"metadata.json: partial draft; {len(omitted)} source items remain")
    return {
        "valid": not errors,
        "present": True,
        "status": status,
        "source_items_covered": len(covered),
        "source_items_total": len(expected_ids),
        "complete_source_coverage": not omitted,
        "empty_english_segments": empty_english_segments,
        "errors": errors,
        "warnings": warnings,
    }


def chinese_alignment_scopes(corpus: Corpus) -> list[dict[str, str]]:
    """Return the complete, ordered Chinese review surface.

    Review is deliberately tracked at physical-source-unit granularity.  This
    avoids pretending that display chapter numbers are unique identifiers and
    keeps the front matter inside the completeness calculation.
    """
    paratext_payload = [
        {
            "paragraph_id": paragraph.paragraph_id,
            "zh_critical": paragraph.zh_critical,
        }
        for paragraph in corpus.paratext_paragraphs
    ]
    scopes = [
        {
            "scope_id": "PT-000001",
            "kind": "paratext",
            "volume_id": "",
            "declared_chapter": "",
            "declared_occurrence": "",
            "source_critical_sha256": sha256_text(
                json.dumps(
                    paratext_payload,
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                )
            ),
        }
    ]
    units_by_volume: defaultdict[str, list[SourceUnit]] = defaultdict(list)
    for unit in corpus.units:
        units_by_volume[unit.volume_id].append(unit)
    for volume in corpus.volumes:
        scopes.append(
            {
                "scope_id": volume.volume_id,
                "kind": "volume-heading",
                "volume_id": volume.volume_id,
                "declared_chapter": "",
                "declared_occurrence": "",
                "source_critical_sha256": sha256_text(volume.heading_critical),
            }
        )
        scopes.extend(
            {
                "scope_id": unit.source_unit_id,
                "kind": "source-unit",
                "volume_id": unit.volume_id,
                "declared_chapter": (
                    str(unit.declared_start)
                    if unit.declared_start == unit.declared_end
                    else f"{unit.declared_start}-{unit.declared_end}"
                ),
                "declared_occurrence": str(unit.declared_occurrence),
                "source_critical_sha256": unit.critical_sha256,
            }
            for unit in units_by_volume[volume.volume_id]
        )
    return scopes


def _ordered_unique_strings(values: Iterable[str]) -> list[str]:
    """Preserve evidence order while removing repeated patch identifiers."""
    return list(dict.fromkeys(value for value in values if value))


def chinese_alignment_scope_evidence(corpus: Corpus) -> dict[str, dict[str, Any]]:
    """Return the deterministic source evidence that an M1 dossier must quote.

    These are machine-verifiable anchors, not machine literary judgments.  The
    source-unit paragraph count intentionally retains the corpus convention of
    counting body paragraphs; the separately bound source hash includes its
    heading.
    """
    paragraphs_by_unit: defaultdict[str, list[Paragraph]] = defaultdict(list)
    for paragraph in corpus.paragraphs:
        paragraphs_by_unit[paragraph.source_unit_id].append(paragraph)

    def paragraph_records(paragraphs: Sequence[Paragraph]) -> list[dict[str, Any]]:
        return [
            {
                "paragraph_id": paragraph.paragraph_id,
                "source_line": paragraph.source_line,
                "diplomatic_sha256": paragraph.diplomatic_sha256,
                "critical_sha256": paragraph.critical_sha256,
                "patch_ids": list(paragraph.patch_ids),
            }
            for paragraph in paragraphs
        ]

    paratext = list(corpus.paratext_paragraphs)
    evidence: dict[str, dict[str, Any]] = {
        "PT-000001": {
            "paragraph_count": len(paratext),
            "source_line_start": min(
                (paragraph.source_line for paragraph in paratext), default=0
            ),
            "source_line_end": max(
                (paragraph.source_line for paragraph in paratext), default=0
            ),
            "patch_ids": _ordered_unique_strings(
                patch_id
                for paragraph in paratext
                for patch_id in paragraph.patch_ids
            ),
            "paragraphs": paragraph_records(paratext),
        }
    }
    for volume in corpus.volumes:
        evidence[volume.volume_id] = {
            "paragraph_count": 1,
            "source_line_start": volume.source_line,
            "source_line_end": volume.source_line,
            "patch_ids": list(volume.patch_ids),
            "paragraphs": [],
        }
    for unit in corpus.units:
        paragraphs = paragraphs_by_unit[unit.source_unit_id]
        evidence[unit.source_unit_id] = {
            "paragraph_count": unit.paragraph_count,
            "source_line_start": unit.source_line_start,
            "source_line_end": unit.source_line_end,
            "patch_ids": _ordered_unique_strings(
                [
                    *unit.patch_ids,
                    *(
                        patch_id
                        for paragraph in paragraphs
                        for patch_id in paragraph.patch_ids
                    ),
                ]
            ),
            "paragraphs": paragraph_records(paragraphs),
        }
    return evidence


def _source_unit_han_character_count(
    unit: SourceUnit, paragraphs: Sequence[Paragraph]
) -> int:
    text = "\n".join(
        [unit.heading_critical, *(paragraph.zh_critical for paragraph in paragraphs)]
    )
    return len(HAN_RE.findall(text))


def chinese_alignment_batches(corpus: Corpus) -> list[dict[str, Any]]:
    """Partition M1 into deterministic, volume-local evidence batches.

    Paratext is its own batch.  A volume heading accompanies that volume's
    first batch.  Each body batch has at most twelve source units and at most
    60,000 Han characters.  A source unit that is itself over the character
    ceiling is rejected explicitly rather than silently creating an unbounded
    task.
    """
    batches: list[dict[str, Any]] = [
        {"batch_id": "M1-PT", "volume_id": "", "scope_ids": ["PT-000001"]}
    ]
    paragraphs_by_unit: defaultdict[str, list[Paragraph]] = defaultdict(list)
    for paragraph in corpus.paragraphs:
        paragraphs_by_unit[paragraph.source_unit_id].append(paragraph)
    units_by_volume: defaultdict[str, list[SourceUnit]] = defaultdict(list)
    for unit in corpus.units:
        units_by_volume[unit.volume_id].append(unit)
    for volume in corpus.volumes:
        batch_number = 1
        member_ids: list[str] = [volume.volume_id]
        source_unit_count = 0
        han_character_count = 0

        def emit() -> None:
            nonlocal batch_number, member_ids, source_unit_count, han_character_count
            batches.append(
                {
                    "batch_id": f"M1-{volume.volume_id}-{batch_number:02d}",
                    "volume_id": volume.volume_id,
                    "scope_ids": list(member_ids),
                }
            )
            batch_number += 1
            member_ids = []
            source_unit_count = 0
            han_character_count = 0

        for unit in units_by_volume[volume.volume_id]:
            unit_han_count = _source_unit_han_character_count(
                unit, paragraphs_by_unit[unit.source_unit_id]
            )
            if unit_han_count > M1_ALIGNMENT_BATCH_MAX_HAN_CHARACTERS:
                raise PipelineError(
                    f"{unit.source_unit_id} contains {unit_han_count} Han characters; "
                    f"the M1 batch ceiling is {M1_ALIGNMENT_BATCH_MAX_HAN_CHARACTERS}"
                )
            if source_unit_count and (
                source_unit_count >= M1_ALIGNMENT_BATCH_MAX_SOURCE_UNITS
                or han_character_count + unit_han_count
                > M1_ALIGNMENT_BATCH_MAX_HAN_CHARACTERS
            ):
                emit()
            member_ids.append(unit.source_unit_id)
            source_unit_count += 1
            han_character_count += unit_han_count
        if member_ids:
            emit()
    return batches


def m2_n0_inventory_batches(corpus: Corpus) -> list[dict[str, Any]]:
    """Reuse the proven M1 bounded partition with an M2-specific identity."""
    batches: list[dict[str, Any]] = []
    for batch in chinese_alignment_batches(corpus):
        m1_id = batch["batch_id"]
        suffix = m1_id[3:] if m1_id.startswith("M1-") else m1_id
        batches.append(
            {
                "batch_id": f"M2-N0-{suffix}",
                "volume_id": batch["volume_id"],
                "scope_ids": list(batch["scope_ids"]),
            }
        )
    return batches


def m2_n0_batch_input_manifest(
    corpus: Corpus, batch: dict[str, Any]
) -> dict[str, Any]:
    scopes = chinese_alignment_scopes(corpus)
    scope_order = {scope["scope_id"]: index for index, scope in enumerate(scopes)}
    scopes_by_id = {scope["scope_id"]: scope for scope in scopes}
    inputs: list[dict[str, Any]] = []
    for scope_id in batch["scope_ids"]:
        index = scope_order[scope_id]
        previous_scope = scopes[index - 1] if index else None
        following_scope = scopes[index + 1] if index + 1 < len(scopes) else None
        inputs.append(
            {
                "scope_id": scope_id,
                "source_critical_sha256": scopes_by_id[scope_id][
                    "source_critical_sha256"
                ],
                "previous_scope_id": (
                    previous_scope["scope_id"] if previous_scope is not None else None
                ),
                "following_scope_id": (
                    following_scope["scope_id"] if following_scope is not None else None
                ),
            }
        )
    return {
        "schema_version": 1,
        "stage": "M2",
        "substage": "N0",
        "batch_id": batch["batch_id"],
        "scope_inputs": inputs,
    }


def m2_n0_batch_input_manifest_sha256(
    corpus: Corpus, batch: dict[str, Any]
) -> str:
    return canonical_payload_sha256(m2_n0_batch_input_manifest(corpus, batch))


def m2_n0_batch_subject_sha256(
    scope_ids: Sequence[str], rows_by_scope: dict[str, dict[str, str]]
) -> str:
    return canonical_payload_sha256(
        [
            {
                "scope_id": scope_id,
                "scope_subject_sha256": governed_subject_sha256(
                    rows_by_scope[scope_id], exclude_status=False
                ),
            }
            for scope_id in scope_ids
        ]
    )


def chinese_alignment_batch_subject_sha256(
    scope_ids: Sequence[str], rows_by_scope: dict[str, dict[str, str]]
) -> str:
    """Hash ordered M1 ledger payloads while excluding governance pointers."""
    return canonical_payload_sha256(
        [
            {
                "scope_id": scope_id,
                "scope_subject_sha256": governed_subject_sha256(
                    rows_by_scope[scope_id], exclude_status=False
                ),
            }
            for scope_id in scope_ids
        ]
    )


M1_ALIGNMENT_INPUT_PATHS = (
    "data/editorial/patches.json",
    "data/editorial/issues.tsv",
    "data/editorial/issue-scopes.tsv",
    "data/editorial/typo-candidates.tsv",
)


def chinese_alignment_batch_input_manifest(
    corpus: Corpus, batch: dict[str, Any]
) -> dict[str, Any]:
    """Build the canonical locked-input manifest for one M1 production task."""
    scopes = chinese_alignment_scopes(corpus)
    scope_order = {scope["scope_id"]: index for index, scope in enumerate(scopes)}
    scopes_by_id = {scope["scope_id"]: scope for scope in scopes}
    evidence = chinese_alignment_scope_evidence(corpus)
    scope_inputs: list[dict[str, Any]] = []
    for scope_id in batch["scope_ids"]:
        index = scope_order[scope_id]
        previous_scope = scopes[index - 1] if index else None
        following_scope = scopes[index + 1] if index + 1 < len(scopes) else None
        scope_inputs.append(
            {
                "scope_id": scope_id,
                "source_critical_sha256": scopes_by_id[scope_id][
                    "source_critical_sha256"
                ],
                "previous_scope": (
                    {
                        "scope_id": previous_scope["scope_id"],
                        "source_critical_sha256": previous_scope[
                            "source_critical_sha256"
                        ],
                    }
                    if previous_scope is not None
                    else None
                ),
                "following_scope": (
                    {
                        "scope_id": following_scope["scope_id"],
                        "source_critical_sha256": following_scope[
                            "source_critical_sha256"
                        ],
                    }
                    if following_scope is not None
                    else None
                ),
                "paragraphs": evidence[scope_id]["paragraphs"],
                "patch_ids": evidence[scope_id]["patch_ids"],
            }
        )
    locked_inputs = [
        {
            "path": relative_path,
            "sha256": sha256_bytes((ROOT / relative_path).read_bytes()),
        }
        for relative_path in M1_ALIGNMENT_INPUT_PATHS
    ]
    return {
        "schema_version": 1,
        "stage": "M1",
        "batch_id": batch["batch_id"],
        "scope_inputs": scope_inputs,
        "locked_inputs": locked_inputs,
    }


def chinese_alignment_batch_input_manifest_sha256(
    corpus: Corpus, batch: dict[str, Any]
) -> str:
    return canonical_payload_sha256(chinese_alignment_batch_input_manifest(corpus, batch))


def _is_timezone_aware_iso8601(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None


def _parse_timezone_aware_iso8601(value: Any) -> datetime | None:
    if not _is_timezone_aware_iso8601(value):
        return None
    assert isinstance(value, str)
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _evidence_timestamp_errors(
    value: Any,
    *,
    label: str,
    not_before: datetime | None = None,
    now: datetime | None = None,
) -> list[str]:
    parsed = _parse_timezone_aware_iso8601(value)
    if parsed is None:
        return [f"{label} must be timezone-aware ISO-8601"]
    actual_now = now or datetime.now(timezone.utc)
    parsed_utc = parsed.astimezone(timezone.utc)
    if parsed_utc > actual_now + timedelta(minutes=5):
        return [f"{label} is implausibly in the future"]
    if not_before is not None and parsed_utc < not_before.astimezone(timezone.utc):
        return [f"{label} predates its accepted adjudication"]
    return []


def _read_m1_json_artifact(
    relative_path: str, *, label: str
) -> tuple[dict[str, Any] | None, list[str]]:
    errors: list[str] = []
    if (
        not relative_path
        or "\\" in relative_path
        or Path(relative_path).is_absolute()
        or Path(relative_path).suffix.lower() != ".json"
    ):
        return None, [f"{label} must be a workspace-relative JSON artifact"]
    path = (ROOT / relative_path).resolve()
    try:
        path.relative_to(ROOT.resolve())
    except ValueError:
        return None, [f"{label} path escapes the workspace"]
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, [f"{label} is missing"]
    except UnicodeDecodeError:
        return None, [f"{label} must be readable UTF-8"]
    except json.JSONDecodeError as exc:
        return None, [f"{label} is invalid JSON: {exc}"]
    if not isinstance(document, dict):
        errors.append(f"{label} root must be an object")
        return None, errors
    return document, errors


def _required_object_keys(
    value: Any, required_keys: set[str], *, label: str
) -> list[str]:
    """Validate machine fields while allowing literary dossiers to evolve."""
    if not isinstance(value, dict):
        return [f"{label} must be an object"]
    missing = sorted(required_keys - set(value))
    return [f"{label} is missing required machine fields {missing}"] if missing else []


def _records_by_declared_item_set(
    value: Any,
    expected_item_ids: Sequence[str],
    *,
    label: str,
    errors: list[str],
) -> dict[str, tuple[int, dict[str, Any]]]:
    """Index item records by ID without assigning literary meaning to order."""
    if not isinstance(value, list):
        errors.append(f"{label} must be a list")
        return {}
    indexed: dict[str, tuple[int, dict[str, Any]]] = {}
    duplicates: set[str] = set()
    invalid_positions: list[int] = []
    for index, record in enumerate(value):
        if not isinstance(record, dict) or not isinstance(record.get("item_id"), str):
            invalid_positions.append(index)
            continue
        item_id = record["item_id"]
        if item_id in indexed:
            duplicates.add(item_id)
            continue
        indexed[item_id] = (index, record)
    expected = set(expected_item_ids)
    actual = set(indexed)
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    if invalid_positions or duplicates or missing or extra:
        errors.append(
            f"{label} must cover the declared item set exactly; "
            f"missing={missing}, extra={extra}, duplicates={sorted(duplicates)}, "
            f"invalid_positions={invalid_positions}"
        )
    return indexed


def _records_by_declared_scope_set(
    value: Any,
    expected_scope_ids: Sequence[str],
    *,
    label: str,
    errors: list[str],
) -> dict[str, tuple[int, dict[str, Any]]]:
    """Index scope records without treating JSON order as editorial meaning."""
    if not isinstance(value, list):
        errors.append(f"{label} must be a list")
        return {}
    indexed: dict[str, tuple[int, dict[str, Any]]] = {}
    duplicates: set[str] = set()
    invalid_positions: list[int] = []
    for index, record in enumerate(value):
        if not isinstance(record, dict) or not isinstance(record.get("scope_id"), str):
            invalid_positions.append(index)
            continue
        scope_id = record["scope_id"]
        if scope_id in indexed:
            duplicates.add(scope_id)
            continue
        indexed[scope_id] = (index, record)
    expected = set(expected_scope_ids)
    actual = set(indexed)
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    if invalid_positions or duplicates or missing or extra:
        errors.append(
            f"{label} must cover the declared scope set exactly; "
            f"missing={missing}, extra={extra}, duplicates={sorted(duplicates)}, "
            f"invalid_positions={invalid_positions}"
        )
    return indexed


def validate_m1_alignment_batch_artifacts(
    corpus: Corpus,
    *,
    batch: dict[str, Any],
    rows_by_scope: dict[str, dict[str, str]],
    receipts: dict[str, Any],
    producer_receipt_id: str,
    review_receipt_id: str,
    adjudication_receipt_id: str,
    dossier_path: str,
    subject_sha256: str,
) -> list[str]:
    """Validate M1 artifacts against the current governed scopes and input manifest.

    The existing contract locks global editorial ledgers, ordered scopes,
    neighboring source hashes, paragraph hashes, and patch IDs. Historical
    manifests remain evidence; a current chain must bind the recomputed manifest.
    """
    errors: list[str] = []
    by_id = receipts.get("by_id", {})
    producer_receipt = by_id.get(producer_receipt_id)
    review_receipt = by_id.get(review_receipt_id)
    adjudication_receipt = by_id.get(adjudication_receipt_id)
    if any(
        receipt is None
        for receipt in (producer_receipt, review_receipt, adjudication_receipt)
    ):
        return ["M1 batch artifacts cannot resolve the complete receipt chain"]
    assert producer_receipt is not None
    assert review_receipt is not None
    assert adjudication_receipt is not None

    try:
        input_manifest_sha256 = chinese_alignment_batch_input_manifest_sha256(
            corpus, batch
        )
    except OSError as exc:
        return [f"M1 batch locked input is unavailable: {exc}"]
    producer, producer_errors = _read_m1_json_artifact(
        dossier_path, label="M1 producer dossier"
    )
    errors.extend(producer_errors)
    if producer is not None:
        errors.extend(
            _required_object_keys(
                producer,
                M1_ALIGNMENT_BATCH_DOSSIER_REQUIRED_KEYS,
                label="M1 producer dossier",
            )
        )
        expected_root = {
            "schema_version": 1,
            "dossier_type": "m1-alignment-batch",
            "stage": "M1",
            "batch_id": batch["batch_id"],
            "subject_sha256": subject_sha256,
        }
        for field_name, expected_value in expected_root.items():
            if producer.get(field_name) != expected_value:
                errors.append(
                    f"M1 producer dossier {field_name} must be {expected_value!r}"
                )
        producer_input = producer.get("input_manifest_sha256")
        if producer_input != producer_receipt.get("input_sha256"):
            errors.append(
                "M1 producer dossier input_manifest_sha256 must equal its producer receipt input_sha256"
            )
        if producer_input != input_manifest_sha256:
            errors.append(
                "M1 producer dossier input_manifest_sha256 must equal the current M1 manifest"
            )
        if producer_receipt.get("input_sha256") != input_manifest_sha256:
            errors.append(
                "M1 producer receipt input_sha256 must equal the current M1 manifest"
            )
        expected_scope_ids = list(batch["scope_ids"])
        indexed_records = _records_by_declared_scope_set(
            producer.get("scope_records"),
            expected_scope_ids,
            label="M1 producer dossier scope_records",
            errors=errors,
        )
        for scope_id in sorted(set(expected_scope_ids)):
            indexed = indexed_records.get(scope_id)
            if indexed is None:
                continue
            index, record = indexed
            label = f"M1 producer scope_records[{index}]"
            errors.extend(
                _required_object_keys(
                    record, M1_ALIGNMENT_SCOPE_RECORD_REQUIRED_KEYS, label=label
                )
            )
            row = rows_by_scope[scope_id]
            expected_values = {
                "scope_subject_sha256": governed_subject_sha256(
                    row, exclude_status=False
                ),
                "source_critical_sha256": row["source_critical_sha256"],
                "review_status": row["review_status"],
            }
            for field_name, expected_value in expected_values.items():
                if record.get(field_name) != expected_value:
                    errors.append(
                        f"{label}.{field_name} does not match current ledger/source evidence"
                    )
            expected_issue_ids = {
                value.strip()
                for value in row.get("issue_ids", "").split(";")
                if value.strip()
            }
            issue_ids = record.get("issue_ids")
            if (
                not isinstance(issue_ids, list)
                or any(not isinstance(issue_id, str) for issue_id in issue_ids)
                or set(issue_ids) != expected_issue_ids
                or len(issue_ids) != len(set(issue_ids))
            ):
                errors.append(
                    f"{label}.issue_ids does not match the governed ledger issue set"
                )

    review, review_errors = _read_m1_json_artifact(
        review_receipt.get("output_path", ""), label="M1 counter-review artifact"
    )
    errors.extend(review_errors)
    if review is not None:
        errors.extend(
            _required_object_keys(
                review,
                M1_ALIGNMENT_REVIEW_REQUIRED_KEYS,
                label="M1 counter-review artifact",
            )
        )
        expected_review_root = {
            "schema_version": 1,
            "dossier_type": "m1-alignment-batch-counter-review",
            "stage": "M1",
            "batch_id": batch["batch_id"],
            "producer_receipt_id": producer_receipt_id,
            "producer_output_sha256": producer_receipt["output_sha256"],
            "subject_sha256": subject_sha256,
        }
        for field_name, expected_value in expected_review_root.items():
            if review.get(field_name) != expected_value:
                errors.append(
                    f"M1 counter-review {field_name} must be {expected_value!r}"
                )
        expected_scope_ids = list(batch["scope_ids"])
        indexed_records = _records_by_declared_scope_set(
            review.get("scope_reviews"),
            expected_scope_ids,
            label="M1 counter-review scope_reviews",
            errors=errors,
        )
        for scope_id in sorted(set(expected_scope_ids)):
            indexed = indexed_records.get(scope_id)
            if indexed is None:
                continue
            index, record = indexed
            label = f"M1 counter-review scope_reviews[{index}]"
            errors.extend(
                _required_object_keys(
                    record, M1_ALIGNMENT_SCOPE_REVIEW_REQUIRED_KEYS, label=label
                )
            )
            row = rows_by_scope[scope_id]
            if record.get("scope_subject_sha256") != governed_subject_sha256(
                row, exclude_status=False
            ):
                errors.append(
                    f"{label}.scope_subject_sha256 does not match the governed ledger row"
                )
            if record.get("recommendation") not in CHINESE_REVIEW_STATUSES:
                errors.append(
                    f"{label}.recommendation must be a valid independent review disposition"
                )

    adjudication, adjudication_errors = _read_m1_json_artifact(
        adjudication_receipt.get("output_path", ""),
        label="M1 adjudication artifact",
    )
    errors.extend(adjudication_errors)
    if adjudication is not None:
        errors.extend(
            _required_object_keys(
                adjudication,
                M1_ALIGNMENT_ADJUDICATION_REQUIRED_KEYS,
                label="M1 adjudication artifact",
            )
        )
        expected_adjudication_root = {
            "schema_version": 1,
            "dossier_type": "m1-alignment-batch-adjudication",
            "stage": "M1",
            "batch_id": batch["batch_id"],
            "producer_receipt_id": producer_receipt_id,
            "review_receipt_id": review_receipt_id,
            "review_output_sha256": review_receipt["output_sha256"],
            "subject_sha256": subject_sha256,
            "disposition": "accepted",
        }
        for field_name, expected_value in expected_adjudication_root.items():
            if adjudication.get(field_name) != expected_value:
                errors.append(
                    f"M1 adjudication {field_name} must be {expected_value!r}"
                )
        expected_scope_ids = list(batch["scope_ids"])
        indexed_records = _records_by_declared_scope_set(
            adjudication.get("scope_adjudications"),
            expected_scope_ids,
            label="M1 adjudication scope_adjudications",
            errors=errors,
        )
        for scope_id in sorted(set(expected_scope_ids)):
            indexed = indexed_records.get(scope_id)
            if indexed is None:
                continue
            index, record = indexed
            label = f"M1 adjudication scope_adjudications[{index}]"
            errors.extend(
                _required_object_keys(
                    record,
                    M1_ALIGNMENT_SCOPE_ADJUDICATION_REQUIRED_KEYS,
                    label=label,
                )
            )
            row = rows_by_scope[scope_id]
            expected_values = {
                "scope_subject_sha256": governed_subject_sha256(
                    row, exclude_status=False
                ),
                "disposition": row["review_status"],
            }
            for field_name, expected_value in expected_values.items():
                if record.get(field_name) != expected_value:
                    errors.append(
                        f"{label}.{field_name} does not match the governed ledger row"
                    )
    return errors


def m1_unresolved_typo_candidate_ids() -> list[str]:
    """Return candidate IDs that must be researched or formally routed before M1."""
    typo_path = ROOT / "data" / "editorial" / "typo-candidates.tsv"
    try:
        with typo_path.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
    except FileNotFoundError as exc:
        raise PipelineError(
            "M1 completion requires data/editorial/typo-candidates.tsv"
        ) from exc
    return [
        row.get("candidate_id", "<unknown>")
        for row in rows
        if row.get("status", "").startswith("needs-")
    ]


def validate_chinese_alignment(
    corpus: Corpus,
    *,
    status_path: Path = CHINESE_REVIEW_STATUS_PATH,
) -> dict[str, Any]:
    """Validate the coverage ledger for systematic Chinese-source review."""
    errors: list[str] = []
    warnings: list[str] = []
    receipts = validate_task_receipts()
    if not receipts["valid"]:
        errors.extend(
            f"Codex task receipts: {message}" for message in receipts["errors"]
        )
    scopes = chinese_alignment_scopes(corpus)
    expected = {scope["scope_id"]: scope for scope in scopes}
    batches = chinese_alignment_batches(corpus)
    known_issue_ids: set[str] = set()
    issue_metadata: dict[str, dict[str, str]] = {}
    issues_path = ROOT / "data" / "editorial" / "issues.tsv"
    try:
        with issues_path.open("r", encoding="utf-8", newline="") as handle:
            issue_rows = list(csv.DictReader(handle, delimiter="\t"))
            issue_metadata = {
                row.get("issue_id", ""): row
                for row in issue_rows
                if row.get("issue_id")
            }
            known_issue_ids = set(issue_metadata)
    except FileNotFoundError:
        errors.append(f"required issue ledger is missing: {issues_path}")
    issue_scope_links: set[tuple[str, str, str]] = set()
    try:
        with ISSUE_SCOPES_PATH.open("r", encoding="utf-8", newline="") as handle:
            raw_issue_scope_rows = list(csv.reader(handle, delimiter="\t"))
        if not raw_issue_scope_rows or tuple(raw_issue_scope_rows[0]) != ISSUE_SCOPE_HEADER:
            errors.append(
                f"{ISSUE_SCOPES_PATH.name}: header must be {list(ISSUE_SCOPE_HEADER)}"
            )
        else:
            for row_number, values in enumerate(raw_issue_scope_rows[1:], start=2):
                prefix = f"{ISSUE_SCOPES_PATH.name}:{row_number}"
                if len(values) != len(ISSUE_SCOPE_HEADER):
                    errors.append(
                        f"{prefix}: expected {len(ISSUE_SCOPE_HEADER)} TSV fields"
                    )
                    continue
                link = dict(zip(ISSUE_SCOPE_HEADER, values, strict=True))
                key = (link["issue_id"], link["scope_id"], link["relation"])
                if key in issue_scope_links:
                    errors.append(f"{prefix}: duplicate issue/scope/relation link")
                issue_scope_links.add(key)
                if link["issue_id"] not in known_issue_ids:
                    errors.append(f"{prefix}: unknown issue_id {link['issue_id']!r}")
                if link["scope_id"] not in expected:
                    errors.append(f"{prefix}: unknown scope_id {link['scope_id']!r}")
                if link["relation"] not in {
                    "unresolved-source-condition",
                    "repair-applied",
                    "review-context",
                }:
                    errors.append(f"{prefix}: invalid relation {link['relation']!r}")
                if not link["notes"].strip():
                    errors.append(f"{prefix}: notes are required")
    except FileNotFoundError:
        errors.append(f"required issue/scope ledger is missing: {ISSUE_SCOPES_PATH}")

    rows: list[dict[str, str]] = []
    try:
        with status_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            actual_header = tuple(reader.fieldnames or ())
            if actual_header != CHINESE_REVIEW_HEADER:
                errors.append(
                    f"{status_path.name}: header mismatch; expected "
                    f"{list(CHINESE_REVIEW_HEADER)}, got {list(actual_header)}"
                )
            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    errors.append(
                        f"{status_path.name}:{row_number}: too many TSV fields"
                    )
                    continue
                normalized = {
                    key: (value if isinstance(value, str) else "")
                    for key, value in row.items()
                    if key is not None
                }
                if not any(normalized.values()):
                    errors.append(f"{status_path.name}:{row_number}: empty row")
                    continue
                normalized["_row_number"] = str(row_number)
                rows.append(normalized)
    except FileNotFoundError:
        errors.append(f"required Chinese alignment ledger is missing: {status_path}")

    seen: set[str] = set()
    rows_by_scope: dict[str, dict[str, str]] = {}
    row_status_by_scope: dict[str, str] = {}
    row_issue_ids_by_scope: dict[str, set[str]] = {}
    status_counts: Counter[str] = Counter()
    final_count = 0
    reviewed_count = 0
    for row in rows:
        row_number = row.pop("_row_number")
        prefix = f"{status_path.name}:{row_number}"
        scope_id = row.get("scope_id", "")
        if scope_id in seen:
            errors.append(f"{prefix}: duplicate scope_id {scope_id}")
            continue
        seen.add(scope_id)
        scope = expected.get(scope_id)
        if scope is None:
            errors.append(f"{prefix}: unknown scope_id {scope_id!r}")
            continue
        for field_name in (
            "kind",
            "volume_id",
            "declared_chapter",
            "declared_occurrence",
        ):
            if row.get(field_name, "") != scope[field_name]:
                errors.append(
                    f"{prefix}: {field_name} must be {scope[field_name]!r}"
                )
        status = row.get("review_status", "")
        if status not in CHINESE_REVIEW_STATUSES:
            errors.append(f"{prefix}: invalid review_status {status!r}")
            continue
        row_status_by_scope[scope_id] = status
        rows_by_scope[scope_id] = row
        status_counts[status] += 1
        if status != "unreviewed":
            reviewed_count += 1
        if status in CHINESE_REVIEW_FINAL_STATUSES:
            final_count += 1
        source_hash = row.get("source_critical_sha256", "")
        subject_sha256 = governed_subject_sha256(row, exclude_status=False)
        if source_hash and source_hash != scope["source_critical_sha256"]:
            errors.append(f"{prefix}: stale source_critical_sha256")
        if status != "unreviewed":
            if source_hash != scope["source_critical_sha256"]:
                errors.append(f"{prefix}: reviewed row requires the current source hash")
            if status not in CHINESE_REVIEW_FINAL_STATUSES:
                for message in validate_producer_receipt(
                    receipts,
                    producer_receipt_id=row.get("producer_receipt_id", "").strip(),
                    stage="M1",
                    scope_id=scope_id,
                    dossier_path=row.get("dossier_path", "").strip(),
                    subject_sha256=subject_sha256,
                ):
                    errors.append(f"{prefix}: {message}")
            if not _is_timezone_aware_iso8601(row.get("updated_at", "")):
                errors.append(
                    f"{prefix}: reviewed row requires timezone-aware ISO-8601 updated_at"
                )
        if status == "repaired" and not row.get("issue_ids", "").strip():
            errors.append(f"{prefix}: repaired row requires issue_ids")
        if status == "unresolvable":
            if not row.get("issue_ids", "").strip():
                errors.append(f"{prefix}: unresolvable row requires issue_ids")
            if not row.get("notes", "").strip():
                errors.append(f"{prefix}: unresolvable row requires notes")
        issue_ids = [
            value.strip()
            for value in row.get("issue_ids", "").split(";")
            if value.strip()
        ]
        row_issue_ids_by_scope[scope_id] = set(issue_ids)
        unknown_issue_ids = sorted(set(issue_ids) - known_issue_ids)
        if unknown_issue_ids:
            errors.append(f"{prefix}: unknown issue_ids {unknown_issue_ids}")
        if status == "unresolvable":
            for issue_id in issue_ids:
                if (
                    issue_id,
                    scope_id,
                    "unresolved-source-condition",
                ) not in issue_scope_links:
                    errors.append(
                        f"{prefix}: {issue_id} is not linked to {scope_id} as an unresolved source condition"
                    )
                metadata = issue_metadata.get(issue_id, {})
                if metadata.get("status") not in {"detected", "accepted", "open"}:
                    errors.append(
                        f"{prefix}: {issue_id} is not an open/accepted unresolved issue"
                    )
        for field_name in CHINESE_REVIEW_HEADER:
            value = row.get(field_name, "")
            if any(character in value for character in ("\t", "\r", "\n")):
                errors.append(f"{prefix}: {field_name} contains a TSV control character")

    final_batch_count = 0
    for batch in batches:
        batch_id = batch["batch_id"]
        batch_scope_ids = list(batch["scope_ids"])
        present_rows = [
            rows_by_scope[scope_id]
            for scope_id in batch_scope_ids
            if scope_id in rows_by_scope
        ]
        if not any(
            row["review_status"] in CHINESE_REVIEW_FINAL_STATUSES
            for row in present_rows
        ):
            continue
        nonfinal_or_missing = [
            scope_id
            for scope_id in batch_scope_ids
            if scope_id not in rows_by_scope
            or rows_by_scope[scope_id]["review_status"]
            not in CHINESE_REVIEW_FINAL_STATUSES
        ]
        if nonfinal_or_missing:
            errors.append(
                f"{batch_id}: final status is batch-atomic; nonfinal or missing scopes "
                f"{nonfinal_or_missing}"
            )
            continue
        final_batch_count += 1
        governance_tuples = {
            (
                rows_by_scope[scope_id].get("producer_receipt_id", "").strip(),
                rows_by_scope[scope_id].get("review_receipt_id", "").strip(),
                rows_by_scope[scope_id].get("adjudication_receipt_id", "").strip(),
                rows_by_scope[scope_id].get("dossier_path", "").strip(),
            )
            for scope_id in batch_scope_ids
        }
        if len(governance_tuples) != 1:
            errors.append(
                f"{batch_id}: every final ledger row must share one receipt chain and producer dossier"
            )
            continue
        (
            producer_receipt_id,
            review_receipt_id,
            adjudication_receipt_id,
            dossier_path,
        ) = next(iter(governance_tuples))
        subject_sha256 = chinese_alignment_batch_subject_sha256(
            batch_scope_ids, rows_by_scope
        )
        chain_errors = validate_receipt_chain(
            receipts,
            producer_receipt_id=producer_receipt_id,
            review_receipt_id=review_receipt_id,
            adjudication_receipt_id=adjudication_receipt_id,
            stage="M1",
            scope_id=batch_id,
            dossier_path=dossier_path,
            subject_sha256=subject_sha256,
        )
        errors.extend(f"{batch_id}: {message}" for message in chain_errors)
        if not chain_errors:
            errors.extend(
                f"{batch_id}: {message}"
                for message in validate_m1_alignment_batch_artifacts(
                    corpus,
                    batch=batch,
                    rows_by_scope=rows_by_scope,
                    receipts=receipts,
                    producer_receipt_id=producer_receipt_id,
                    review_receipt_id=review_receipt_id,
                    adjudication_receipt_id=adjudication_receipt_id,
                    dossier_path=dossier_path,
                    subject_sha256=subject_sha256,
                )
            )

    for issue_id, scope_id, relation in sorted(issue_scope_links):
        if relation != "unresolved-source-condition":
            continue
        if issue_metadata.get(issue_id, {}).get("status") not in {
            "detected",
            "accepted",
            "open",
        }:
            continue
        scope_status = row_status_by_scope.get(scope_id, "unreviewed")
        if scope_status == "approved":
            errors.append(
                f"{scope_id}: cannot be approved while active unresolved issue {issue_id} is linked"
            )
        elif scope_status == "unresolvable" and issue_id not in row_issue_ids_by_scope.get(
            scope_id, set()
        ):
            errors.append(
                f"{scope_id}: unresolvable final row must cite linked issue {issue_id}"
            )

    implicit_unreviewed = len(expected) - len(seen & set(expected))
    status_counts["unreviewed"] += implicit_unreviewed
    if implicit_unreviewed:
        warnings.append(
            f"{implicit_unreviewed} review scopes have no row and remain implicitly unreviewed"
        )
    total = len(scopes)
    if final_count == total and len(seen & set(expected)) == total:
        try:
            unresolved_candidates = m1_unresolved_typo_candidate_ids()
        except PipelineError as exc:
            errors.append(str(exc))
        else:
            if unresolved_candidates:
                errors.append(
                    "M1 completion is blocked by unresolved typo candidates with "
                    "needs-* status: "
                    + ", ".join(unresolved_candidates)
                )
    complete = not errors and final_count == total
    return {
        "valid": not errors,
        "complete_for_translation": complete,
        "scope_total": total,
        "row_count": len(rows),
        "reviewed_scope_count": reviewed_count,
        "final_scope_count": final_count,
        "batch_total": len(batches),
        "final_batch_count": final_batch_count,
        "implicit_unreviewed": implicit_unreviewed,
        "status_counts": {
            status: status_counts.get(status, 0)
            for status in sorted(CHINESE_REVIEW_STATUSES)
        },
        "errors": errors,
        "warnings": warnings,
        "scopes": scopes,
    }


def chinese_alignment_template(report: dict[str, Any]) -> str:
    lines = ["\t".join(CHINESE_REVIEW_HEADER)]
    for scope in report["scopes"]:
        row = {
            **scope,
            "review_status": "unreviewed",
            "producer_receipt_id": "",
            "review_receipt_id": "",
            "adjudication_receipt_id": "",
            "dossier_path": "",
            "updated_at": "",
            "issue_ids": "",
            "notes": "",
        }
        lines.append("\t".join(row[field] for field in CHINESE_REVIEW_HEADER))
    return "\n".join(lines) + "\n"


def chinese_alignment_markdown(report: dict[str, Any]) -> str:
    return "\n".join(
        [
            "# 中文全文对齐与校勘覆盖报告",
            "",
            f"账本结构校验：{'通过' if report['valid'] else '未通过'}。",
            f"翻译前覆盖完成：{'是' if report['complete_for_translation'] else '否'}。",
            f"审查范围：{report['scope_total']:,}（前置文本 1 + 卷题 13 + "
            f"正文物理单元 {report['scope_total'] - 14:,}）。",
            f"已进入 Codex 校勘流程：{report['reviewed_scope_count']:,}；"
            f"三任务终审或留疑裁定：{report['final_scope_count']:,}。",
            f"未登记而视为未审：{report['implicit_unreviewed']:,}。",
            "",
            "状态计数：",
            "",
            *(
                f"- `{status}`：{count:,}"
                for status, count in report["status_counts"].items()
            ),
            "",
            f"错误/警告：{len(report['errors'])}/{len(report['warnings'])}。",
            "",
            "本报告只证明覆盖账本与当前中文修订层绑定；它不把外部网页、"
            "既有英译或平台目录当作校勘依据。",
            "",
        ]
    )


def validate_m2_n0_batch_artifacts(
    corpus: Corpus,
    *,
    batch: dict[str, Any],
    rows_by_scope: dict[str, dict[str, str]],
    receipts: dict[str, Any],
    producer_receipt_id: str,
    review_receipt_id: str,
    adjudication_receipt_id: str,
    dossier_path: str,
    subject_sha256: str,
) -> list[str]:
    errors: list[str] = []
    by_id = receipts.get("by_id", {})
    producer_receipt = by_id.get(producer_receipt_id)
    review_receipt = by_id.get(review_receipt_id)
    adjudication_receipt = by_id.get(adjudication_receipt_id)
    if any(
        receipt is None
        for receipt in (producer_receipt, review_receipt, adjudication_receipt)
    ):
        return ["M2 N0 batch artifacts cannot resolve the complete receipt chain"]
    assert producer_receipt is not None
    assert review_receipt is not None
    assert adjudication_receipt is not None
    input_sha256 = m2_n0_batch_input_manifest_sha256(corpus, batch)
    if producer_receipt.get("input_sha256") != input_sha256:
        errors.append("producer input_sha256 does not match the current M2 N0 manifest")

    producer, artifact_errors = _read_m1_json_artifact(
        dossier_path, label="M2 N0 producer dossier"
    )
    errors.extend(artifact_errors)
    expected_scope_ids = list(batch["scope_ids"])
    if producer is not None:
        errors.extend(
            _required_object_keys(
                producer,
                M2_N0_PRODUCER_REQUIRED_KEYS,
                label="M2 N0 producer dossier",
            )
        )
        expected_root = {
            "schema_version": 1,
            "dossier_type": "m2-n0-inventory-batch",
            "stage": "M2",
            "batch_id": batch["batch_id"],
            "input_manifest_sha256": input_sha256,
            "subject_sha256": subject_sha256,
        }
        for field_name, expected_value in expected_root.items():
            if producer.get(field_name) != expected_value:
                errors.append(
                    f"M2 N0 producer {field_name} must be {expected_value!r}"
                )
        indexed_records = _records_by_declared_scope_set(
            producer.get("scope_records"),
            expected_scope_ids,
            label="M2 N0 producer scope_records",
            errors=errors,
        )
        for scope_id in sorted(set(expected_scope_ids)):
            indexed = indexed_records.get(scope_id)
            if indexed is None:
                continue
            index, record = indexed
            label = f"M2 N0 producer scope_records[{index}]"
            errors.extend(
                _required_object_keys(
                    record, M2_N0_SCOPE_RECORD_REQUIRED_KEYS, label=label
                )
            )
            row = rows_by_scope[scope_id]
            expected_values = {
                "scope_subject_sha256": governed_subject_sha256(
                    row, exclude_status=False
                ),
                "source_critical_sha256": row["source_critical_sha256"],
                "inventory_status": row["inventory_status"],
            }
            for field_name, expected_value in expected_values.items():
                if record.get(field_name) != expected_value:
                    errors.append(
                        f"{label}.{field_name} does not match the ledger"
                    )
            expected_item_ids = {
                value for value in row["item_ids"].split(";") if value
            }
            item_ids = record.get("item_ids")
            if (
                not isinstance(item_ids, list)
                or any(not isinstance(item_id, str) for item_id in item_ids)
                or set(item_ids) != expected_item_ids
                or len(item_ids) != len(set(item_ids))
            ):
                errors.append(f"{label}.item_ids does not match the ledger item set")

    review, artifact_errors = _read_m1_json_artifact(
        review_receipt.get("output_path", ""), label="M2 N0 counter-review"
    )
    errors.extend(artifact_errors)
    if review is not None:
        errors.extend(
            _required_object_keys(
                review,
                M2_N0_REVIEW_REQUIRED_KEYS,
                label="M2 N0 counter-review",
            )
        )
        expected_root = {
            "schema_version": 1,
            "dossier_type": "m2-n0-inventory-counter-review",
            "stage": "M2",
            "batch_id": batch["batch_id"],
            "producer_receipt_id": producer_receipt_id,
            "producer_output_sha256": producer_receipt["output_sha256"],
            "subject_sha256": subject_sha256,
        }
        for field_name, expected_value in expected_root.items():
            if review.get(field_name) != expected_value:
                errors.append(f"M2 N0 review {field_name} must be {expected_value!r}")
        indexed_records = _records_by_declared_scope_set(
            review.get("scope_reviews"),
            expected_scope_ids,
            label="M2 N0 review scope_reviews",
            errors=errors,
        )
        for scope_id in sorted(set(expected_scope_ids)):
            indexed = indexed_records.get(scope_id)
            if indexed is None:
                continue
            index, record = indexed
            label = f"M2 N0 review scope_reviews[{index}]"
            errors.extend(
                _required_object_keys(
                    record, M2_N0_SCOPE_REVIEW_REQUIRED_KEYS, label=label
                )
            )
            row = rows_by_scope[scope_id]
            if record.get("scope_subject_sha256") != governed_subject_sha256(
                row, exclude_status=False
            ):
                errors.append(
                    f"{label}.scope_subject_sha256 does not match the ledger"
                )
            if record.get("recommendation") not in N0_INVENTORY_STATUSES:
                errors.append(
                    f"{label}.recommendation must be a valid independent review disposition"
                )

    adjudication, artifact_errors = _read_m1_json_artifact(
        adjudication_receipt.get("output_path", ""), label="M2 N0 adjudication"
    )
    errors.extend(artifact_errors)
    if adjudication is not None:
        errors.extend(
            _required_object_keys(
                adjudication,
                M2_N0_ADJUDICATION_REQUIRED_KEYS,
                label="M2 N0 adjudication",
            )
        )
        expected_root = {
            "schema_version": 1,
            "dossier_type": "m2-n0-inventory-adjudication",
            "stage": "M2",
            "batch_id": batch["batch_id"],
            "producer_receipt_id": producer_receipt_id,
            "review_receipt_id": review_receipt_id,
            "review_output_sha256": review_receipt["output_sha256"],
            "subject_sha256": subject_sha256,
            "disposition": "accepted",
        }
        for field_name, expected_value in expected_root.items():
            if adjudication.get(field_name) != expected_value:
                errors.append(f"M2 N0 adjudication {field_name} must be {expected_value!r}")
        indexed_records = _records_by_declared_scope_set(
            adjudication.get("scope_adjudications"),
            expected_scope_ids,
            label="M2 N0 adjudication scope_adjudications",
            errors=errors,
        )
        for scope_id in sorted(set(expected_scope_ids)):
            indexed = indexed_records.get(scope_id)
            if indexed is None:
                continue
            index, record = indexed
            label = f"M2 N0 adjudication scope_adjudications[{index}]"
            errors.extend(
                _required_object_keys(
                    record,
                    M2_N0_SCOPE_ADJUDICATION_REQUIRED_KEYS,
                    label=label,
                )
            )
            row = rows_by_scope[scope_id]
            expected_values = {
                "scope_subject_sha256": governed_subject_sha256(
                    row, exclude_status=False
                ),
                "disposition": row["inventory_status"],
            }
            for field_name, expected_value in expected_values.items():
                if record.get(field_name) != expected_value:
                    errors.append(
                        f"{label}.{field_name} does not match the ledger"
                    )
    return errors


def validate_n0_inventory_coverage(
    corpus: Corpus,
    item_owners: dict[str, dict[str, str]],
    *,
    coverage_path: Path | None = None,
    receipt_path: Path | None = None,
) -> dict[str, Any]:
    """Validate the whole-corpus N0 census independently of known seed recall."""
    path = coverage_path or (NOMENCLATURE_DIR / "n0-inventory-coverage.tsv")
    errors: list[str] = []
    warnings: list[str] = []
    receipts = validate_task_receipts(receipt_path)
    if not receipts["valid"]:
        errors.extend(
            f"Codex task receipts: {message}" for message in receipts["errors"]
        )
    scopes = chinese_alignment_scopes(corpus)
    expected = {scope["scope_id"]: scope for scope in scopes}
    batches = m2_n0_inventory_batches(corpus)
    rows: list[dict[str, str]] = []
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            raw_rows = list(csv.reader(handle, delimiter="\t"))
    except FileNotFoundError:
        errors.append(f"required N0 inventory coverage ledger is missing: {path}")
        raw_rows = []
    if raw_rows:
        actual_header = tuple(raw_rows[0])
        if actual_header == N0_INVENTORY_LEGACY_HEADER and len(raw_rows) == 1:
            # The checked-in empty scaffold predates bounded M2 batches.  The
            # generated template and every populated ledger use the new header.
            raw_rows = [list(N0_INVENTORY_HEADER)]
            actual_header = N0_INVENTORY_HEADER
        if actual_header != N0_INVENTORY_HEADER:
            errors.append(
                f"{path.name}: header mismatch; expected {list(N0_INVENTORY_HEADER)}, "
                f"got {raw_rows[0]}"
            )
        else:
            for row_number, values in enumerate(raw_rows[1:], start=2):
                if len(values) != len(N0_INVENTORY_HEADER):
                    errors.append(
                        f"{path.name}:{row_number}: expected "
                        f"{len(N0_INVENTORY_HEADER)} TSV fields, found {len(values)}"
                    )
                    continue
                row = dict(zip(N0_INVENTORY_HEADER, values, strict=True))
                row["_row_number"] = str(row_number)
                rows.append(row)
    elif not errors:
        errors.append(f"{path.name}: table is empty")

    active_item_ids = {
        item_id
        for item_id, item in item_owners.items()
        if item.get("research_status") != "deprecated"
    }
    seen_scopes: set[str] = set()
    inventoried_item_ids: set[str] = set()
    status_counts: Counter[str] = Counter()
    final_count = 0
    reviewed_count = 0
    for row in rows:
        row_number = row.pop("_row_number")
        prefix = f"{path.name}:{row_number}"
        scope_id = row["scope_id"]
        if scope_id in seen_scopes:
            errors.append(f"{prefix}: duplicate scope_id {scope_id}")
            continue
        seen_scopes.add(scope_id)
        scope = expected.get(scope_id)
        if scope is None:
            errors.append(f"{prefix}: unknown scope_id {scope_id!r}")
            continue
        for field_name in ("kind", "volume_id"):
            if row[field_name] != scope[field_name]:
                errors.append(
                    f"{prefix}: {field_name} must be {scope[field_name]!r}"
                )
        status = row["inventory_status"]
        if status not in N0_INVENTORY_STATUSES:
            errors.append(f"{prefix}: invalid inventory_status {status!r}")
            continue
        status_counts[status] += 1
        subject_sha256 = governed_subject_sha256(row, exclude_status=False)
        if status != "unreviewed":
            reviewed_count += 1
            if row["source_critical_sha256"] != scope["source_critical_sha256"]:
                errors.append(f"{prefix}: reviewed row requires the current source hash")
            if not _is_timezone_aware_iso8601(row["updated_at"]):
                errors.append(
                    f"{prefix}: reviewed row requires timezone-aware ISO-8601 updated_at"
                )
        elif row["source_critical_sha256"] and row[
            "source_critical_sha256"
        ] != scope["source_critical_sha256"]:
            errors.append(f"{prefix}: stale source_critical_sha256")
        if status in N0_INVENTORY_FINAL_STATUSES:
            final_count += 1
        if status == "needs-review" and not row["notes"].strip():
            errors.append(f"{prefix}: needs-review requires notes")

        item_ids = [
            value.strip() for value in row["item_ids"].split(";") if value.strip()
        ]
        if len(item_ids) != len(set(item_ids)):
            errors.append(f"{prefix}: duplicate item_ids")
        if status == "inventoried" and not item_ids:
            errors.append(f"{prefix}: inventoried scope requires item_ids")
        if status == "no-new-items" and item_ids:
            errors.append(f"{prefix}: no-new-items scope must not list item_ids")
        for item_id in item_ids:
            item = item_owners.get(item_id)
            if item is None:
                errors.append(f"{prefix}: unknown item_id {item_id}")
                continue
            if item_id in inventoried_item_ids:
                errors.append(f"{prefix}: item_id {item_id} is listed by multiple scopes")
                continue
            inventoried_item_ids.add(item_id)
            if item.get("first_source_unit") != scope_id:
                errors.append(
                    f"{prefix}: {item_id} first_source_unit is "
                    f"{item.get('first_source_unit')!r}, not {scope_id!r}"
                )

    rows_by_id = {
        row["scope_id"]: row for row in rows if row.get("scope_id") in expected
    }
    final_batch_count = 0
    for batch in batches:
        batch_id = batch["batch_id"]
        scope_ids = list(batch["scope_ids"])
        final_present = [
            scope_id
            for scope_id in scope_ids
            if rows_by_id.get(scope_id, {}).get("inventory_status")
            in N0_INVENTORY_FINAL_STATUSES
        ]
        if not final_present:
            continue
        nonfinal_or_missing = [
            scope_id
            for scope_id in scope_ids
            if scope_id not in rows_by_id
            or rows_by_id[scope_id]["inventory_status"] not in N0_INVENTORY_FINAL_STATUSES
        ]
        if nonfinal_or_missing:
            errors.append(
                f"{batch_id}: final status is batch-atomic; nonfinal or missing scopes {nonfinal_or_missing}"
            )
            continue
        final_batch_count += 1
        wrong_batch_ids = [
            scope_id
            for scope_id in scope_ids
            if rows_by_id[scope_id].get("review_batch_id", "") != batch_id
        ]
        if wrong_batch_ids:
            errors.append(f"{batch_id}: review_batch_id mismatch for {wrong_batch_ids}")
            continue
        governance = {
            (
                rows_by_id[scope_id]["producer_receipt_id"].strip(),
                rows_by_id[scope_id]["review_receipt_id"].strip(),
                rows_by_id[scope_id]["adjudication_receipt_id"].strip(),
                rows_by_id[scope_id]["dossier_path"].strip(),
            )
            for scope_id in scope_ids
        }
        if len(governance) != 1:
            errors.append(f"{batch_id}: every final row must share one batch receipt chain")
            continue
        producer_id, review_id, adjudication_id, dossier_path = next(iter(governance))
        subject_sha256 = m2_n0_batch_subject_sha256(scope_ids, rows_by_id)
        chain_errors = validate_receipt_chain(
            receipts,
            producer_receipt_id=producer_id,
            review_receipt_id=review_id,
            adjudication_receipt_id=adjudication_id,
            stage="M2",
            scope_id=batch_id,
            dossier_path=dossier_path,
            subject_sha256=subject_sha256,
        )
        errors.extend(f"{batch_id}: {message}" for message in chain_errors)
        if not chain_errors:
            errors.extend(
                f"{batch_id}: {message}"
                for message in validate_m2_n0_batch_artifacts(
                    corpus,
                    batch=batch,
                    rows_by_scope=rows_by_id,
                    receipts=receipts,
                    producer_receipt_id=producer_id,
                    review_receipt_id=review_id,
                    adjudication_receipt_id=adjudication_id,
                    dossier_path=dossier_path,
                    subject_sha256=subject_sha256,
                )
            )

    implicit_unreviewed = len(expected) - len(seen_scopes & set(expected))
    status_counts["unreviewed"] += implicit_unreviewed
    missing_active_items = sorted(active_item_ids - inventoried_item_ids)
    if implicit_unreviewed:
        warnings.append(
            f"{implicit_unreviewed} N0 scopes have no row and remain implicitly unreviewed"
        )
    if missing_active_items:
        warnings.append(
            f"{len(missing_active_items)} active nomenclature items are absent from N0 scope coverage"
        )
    complete = bool(
        not errors
        and final_count == len(scopes)
        and not missing_active_items
    )
    return {
        "valid": not errors,
        "complete": complete,
        "scope_total": len(scopes),
        "row_count": len(rows),
        "reviewed_scope_count": reviewed_count,
        "final_scope_count": final_count,
        "batch_total": len(batches),
        "final_batch_count": final_batch_count,
        "implicit_unreviewed": implicit_unreviewed,
        "active_items_total": len(active_item_ids),
        "active_items_covered": len(active_item_ids & inventoried_item_ids),
        "missing_active_item_ids": missing_active_items,
        "status_counts": {
            status: status_counts.get(status, 0)
            for status in sorted(N0_INVENTORY_STATUSES)
        },
        "errors": errors,
        "warnings": warnings,
        "scopes": scopes,
    }


def n0_inventory_template(report: dict[str, Any]) -> str:
    lines = ["\t".join(N0_INVENTORY_HEADER)]
    for scope in report["scopes"]:
        row = {
            "scope_id": scope["scope_id"],
            "kind": scope["kind"],
            "volume_id": scope["volume_id"],
            "inventory_status": "unreviewed",
            "source_critical_sha256": scope["source_critical_sha256"],
            "review_batch_id": "",
            "producer_receipt_id": "",
            "review_receipt_id": "",
            "adjudication_receipt_id": "",
            "dossier_path": "",
            "updated_at": "",
            "item_ids": "",
            "notes": "",
        }
        lines.append("\t".join(row[field] for field in N0_INVENTORY_HEADER))
    return "\n".join(lines) + "\n"


def _load_nomenclature_table(
    table_name: str,
    errors: list[str],
    *,
    nomenclature_dir: Path | None = None,
    current_view: Any | None = None,
) -> list[dict[str, str]]:
    """Explicit views use canonical logical paths, never the imported root."""
    path = (nomenclature_dir or NOMENCLATURE_DIR) / f"{table_name}.tsv"
    logical_path = f"data/nomenclature/{table_name}.tsv"

    def location():
        return Path(logical_path) if current_view is not None else path.relative_to(ROOT)

    expected_header = NOMENCLATURE_TABLE_SCHEMAS[table_name]
    try:
        if current_view is None:
            with path.open("r", encoding="utf-8", newline="") as handle:
                raw_rows = list(csv.reader(handle, delimiter="\t"))
        else:
            raw_rows = list(csv.reader(
                io.StringIO(current_view.read_bytes(logical_path).decode("utf-8"), newline=""),
                delimiter="\t",
            ))
    except FileNotFoundError:
        errors.append(f"{location()}: required table is missing")
        return []
    if not raw_rows:
        errors.append(f"{location()}: table is empty")
        return []
    actual_header = tuple(raw_rows[0])
    legacy_headers = {
        "items": tuple(field for field in expected_header if field != "alignment_issue_ids"),
        "forms": tuple(field for field in expected_header if field != "alignment_issue_ids"),
        "dossiers": tuple(field for field in expected_header if field != "research_batch_id"),
    }
    legacy_header = legacy_headers.get(table_name)
    if actual_header != expected_header:
        if legacy_header == actual_header and len(raw_rows) == 1:
            # Header-only pre-M2 scaffolding may be upgraded by the first
            # assembler run; populated legacy ledgers are never accepted.
            return []
        errors.append(
            f"{location()}: header does not match the data contract"
        )
        return []
    rows: list[dict[str, str]] = []
    for line_number, values in enumerate(raw_rows[1:], start=2):
        if len(values) != len(expected_header):
            errors.append(
                f"{location()}:{line_number}: expected "
                f"{len(expected_header)} columns, found {len(values)}"
            )
            continue
        if any(any(character in value for character in ("\t", "\r", "\n")) for value in values):
            errors.append(
                f"{location()}:{line_number}: field contains TSV control character"
            )
        row = dict(zip(expected_header, values, strict=True))
        row["_line_number"] = str(line_number)
        rows.append(row)
    return rows


def select_current_actual_uses(
    current_view: Any,
    asset_path: Path | str,
    source_keys_sha256: Sequence[str],
) -> list[dict[str, Any]]:
    """Select full records, indexing each locked asset once per pinned view.

    Neither rendering text, routing owner nor line number identifies a use.
    This is a current-value read only: no receipt or literary acceptance is
    inferred. The caller must verify the pinned view before exposing a result.
    """
    from copy import deepcopy

    if isinstance(source_keys_sha256, (str, bytes)) or not source_keys_sha256 or any(
        not isinstance(key, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", key)
        for key in source_keys_sha256
    ):
        raise PipelineError("actual-use selection requires exact source_key_sha256 values")
    requested = [key.upper() for key in source_keys_sha256]
    if len(set(requested)) != len(requested):
        raise PipelineError("actual-use selection contains duplicate requested source keys")
    logical = current_view._logical(asset_path)
    # Re-enter the pinned binding on every call; cached parsing does not replace
    # byte ownership or the caller's final verify() for backing-file drift.
    current_view.read_bytes(asset_path)
    index = current_view._actual_use_indexes.get(logical)
    if index is None:
        index = {}
        for line_number, row in enumerate(current_view.read_jsonl(asset_path), start=1):
            association = row.get("association") if isinstance(row, dict) else None
            key = association.get("source_key_sha256") if isinstance(association, dict) else None
            if not isinstance(key, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", key):
                raise PipelineError(
                    f"{asset_path}:{line_number}: actual-use record lacks a valid source_key_sha256"
                )
            index.setdefault(key.upper(), []).append(row)
        # Publish only a completely validated index. Duplicate source keys are
        # errors only when selected, as in the original full-scan selector.
        current_view._actual_use_indexes[logical] = index
    for key in requested:
        rows = index.get(key, [])
        if len(rows) != 1:
            raise PipelineError(
                f"{asset_path}: source_key_sha256 {key} matched "
                f"{len(rows)} records; exactly one is required"
            )
    return [deepcopy(index[key][0]) for key in requested]


def select_effective_item_uses(current_view: Any, item: dict[str, Any]) -> list[dict[str, Any]]:
    """Read complete current uses, applying explicit reviewed cross-asset domains.

    Historical keys remain available in the original item. They cannot keep
    routing a corrected person/place use to its former beast owner. No match
    is inferred from English spelling, and unrelated use domains are inherited.
    """
    item_id, record = item.get("item_id"), item.get("item_record")
    if not isinstance(item_id, str) or not isinstance(record, dict) or record.get("item_id") != item_id:
        raise PipelineError("effective uses require an exact current item identity")
    uses = record.get("actual_uses", {})
    if not isinstance(uses, dict):
        raise PipelineError("effective use declarations must be an object")
    selections = {}
    if uses.get("source_key_sha256s"):
        selections[uses.get("current_use_asset")] = list(uses["source_key_sha256s"])
    overlays = uses.get("current_reviewed_use_assets", [])
    if not isinstance(overlays, list):
        raise PipelineError("reviewed use assets must be an explicit list")
    seen_assets = set()
    for overlay in overlays:
        if not isinstance(overlay, dict) or set(overlay) != {
                "current_asset", "source_key_sha256s", "reviewed_source_key_sha256s"}:
            raise PipelineError("reviewed use asset needs an exact domain and selected keys")
        asset, chosen, domain = (overlay[key] for key in
            ("current_asset", "source_key_sha256s", "reviewed_source_key_sha256s"))
        if (not isinstance(asset, str) or asset in seen_assets
                or not isinstance(chosen, list) or not isinstance(domain, list) or not domain
                or any(not isinstance(key, str) or not re.fullmatch(r"[A-F0-9]{64}", key) for key in [*chosen, *domain])
                or len(set(chosen)) != len(chosen) or len(set(domain)) != len(domain)
                or not set(chosen) <= set(domain)):
            raise PipelineError("reviewed use selection has an invalid/duplicate source domain")
        seen_assets.add(asset)
        bindings = [ref for ref in item.get("bindings", []) if isinstance(ref, dict) and ref.get("path") == asset]
        raw = current_view.read_bytes(asset)
        if (len(bindings) != 1 or bindings[0].get("sha256") != sha256_bytes(raw)
                or bindings[0].get("bytes") != len(raw)):
            raise PipelineError("reviewed use asset lacks its item's exact current dependency binding")
        reviewed = select_current_actual_uses(current_view, asset, domain)
        actual = [row["association"]["source_key_sha256"] for row in reviewed
                  if item_id in row.get("current_projection", {}).get("associated_item_ids", [])]
        if actual != chosen:
            raise PipelineError("reviewed use keys disagree with their effective object relations")
        selections[asset] = [key for key in selections.get(asset, []) if key not in domain] + chosen
    result = []
    for asset, keys in selections.items():
        if not isinstance(asset, str):
            raise PipelineError("effective use keys have no exact asset")
        if keys:
            result.extend({"current_asset": asset, "record": row}
                          for row in select_current_actual_uses(current_view, asset, keys))
    return result


def select_current_local_uses(current_view: Any, asset_path: Path | str, item_id: str,
                              local_use_keys: Sequence[str]) -> list[dict[str, Any]]:
    """Return complete reviewed nominal uses; local keys are asset-scoped.

    These are not sentence translations or invented occurrences. Keep the
    full source, consumed span, speaker conditions and original local identity.
    """
    if (not isinstance(item_id, str) or not item_id
            or isinstance(local_use_keys, (str, bytes)) or not local_use_keys
            or any(not isinstance(key, str) or not key for key in local_use_keys)
            or len(set(local_use_keys)) != len(local_use_keys)):
        raise PipelineError("local-use selection requires an owner and unique local keys")
    matches = {}
    for row in current_view.read_jsonl(asset_path):
        key = row.get("local_use_key") if isinstance(row, dict) else None
        if not isinstance(key, str) or not key or key in matches:
            raise PipelineError("local-use asset has missing/duplicate local keys")
        matches[key] = row
    selected = []
    for key in local_use_keys:
        row = matches.get(key)
        if row is None or row.get("item_id") != item_id:
            raise PipelineError("local-use key is absent or belongs to another object")
        text, span = row.get("full_zh_critical"), row.get("span_zero_based_half_open")
        if (not isinstance(text, str) or sha256_bytes(text.encode("utf-8")) != row.get("critical_text_sha256")
                or not isinstance(span, list) or len(span) != 2
                or any(type(offset) is not int for offset in span)
                or not 0 <= span[0] < span[1] <= len(text)
                or text[span[0]:span[1]] != row.get("consumed_zh")
                or not row.get("voice_and_conditions") or not row.get("after_english")):
            raise PipelineError("current local use lost source anchor or literary conditions")
        selected.append(row)
    return selected


def select_current_actual_use(
    current_view: Any,
    asset_path: Path | str,
    source_key_sha256: str,
) -> dict[str, Any]:
    """Single-record convenience wrapper for the exact asset/key selector."""
    return select_current_actual_uses(current_view, asset_path, [source_key_sha256])[0]


def load_editorial_current_inputs(
    current_view: Any,
    *,
    translation_members: Sequence[str] | None = None,
    metadata_present: bool | None = None,
) -> dict[str, Any]:
    """Read one candidate-only table/M4 view, not historical acceptance evidence.

    Deliberately does not run old whole-package validators or interpret copied
    status/receipt fields as acceptance of these current values. The explicit
    view must bind every requested input; missing bindings fail closed.
    Translation membership/presence must be explicitly declared: None means
    unknown, whereas []/False declares empty/absent within this view. A complete
    boundary here does not prove that the view is the formally published one.
    """
    view_paths = set(current_view.paths)
    unit_members = None
    if translation_members is not None:
        if (not isinstance(translation_members, Sequence)
                or isinstance(translation_members, (str, bytes))
                or any(not isinstance(path, str) or not re.fullmatch(
                    r"translation/en/units/[^/\\]+\.json", path
                ) for path in translation_members)):
            raise PipelineError("translation members must be complete project-relative unit JSON paths")
        unit_members = list(translation_members)
        if len({path.casefold() for path in unit_members}) != len(unit_members):
            raise PipelineError("translation members contain duplicate/ambiguous paths")
        bound_units = {
            path for path in view_paths
            if path.casefold().startswith("translation/en/units/")
            and path.casefold().endswith(".json")
        }
        if set(unit_members) != bound_units:
            raise PipelineError("translation member boundary differs from the pinned view")
    metadata_logical = "translation/en/metadata.json"
    if metadata_present is not None:
        if type(metadata_present) is not bool:
            raise PipelineError("metadata presence must be explicitly True, False or None")
        bound_metadata = {path for path in view_paths if path.casefold() == metadata_logical}
        if bound_metadata != ({metadata_logical} if metadata_present else set()):
            raise PipelineError("metadata presence boundary differs from the pinned view")
    errors: list[str] = []
    termbase = {
        name: _load_termbase_table(TERMBASE_DIR, name, errors, current_view=current_view)
        for name in TERMBASE_TABLE_SCHEMAS
    }
    nomenclature = {
        name: _load_nomenclature_table(name, errors, current_view=current_view)
        for name in NOMENCLATURE_TABLE_SCHEMAS
    }
    research_sources = None
    if "data/research/sources.tsv" in view_paths:
        rows = list(csv.reader(io.StringIO(current_view.read_text("data/research/sources.tsv")), delimiter="\t"))
        if (not rows or tuple(rows[0]) != RESEARCH_SOURCE_HEADER
                or any(len(row) != len(RESEARCH_SOURCE_HEADER) for row in rows[1:])):
            raise PipelineError("current research sources have an incompatible header/row")
        research_sources = [dict(zip(RESEARCH_SOURCE_HEADER, row)) for row in rows[1:]]
        if len({row["source_id"] for row in research_sources}) != len(research_sources):
            raise PipelineError("current research sources have duplicate identities")
    termbase_manifest = current_view.read_json("data/termbase/corpus-manifest.json")
    nomenclature_manifest = current_view.read_json("data/nomenclature/manifest.json")
    screening = None
    if isinstance(nomenclature_manifest, dict) and "screening_evidence" in nomenclature_manifest:
        reference = nomenclature_manifest["screening_evidence"]
        if not isinstance(reference, dict) or not {"path", "sha256"} <= reference.keys():
            raise PipelineError("current M2 screening requires an exact path/hash reference")
        screening_path, screening_hash = reference["path"], reference["sha256"]
        if (not isinstance(screening_path, str) or not screening_path
                or "\\" in screening_path or ".." in PurePosixPath(screening_path).parts
                or PurePosixPath(screening_path).is_absolute() or PureWindowsPath(screening_path).drive
                or PurePosixPath(screening_path).as_posix() != screening_path
                or not isinstance(screening_hash, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", screening_hash)):
            raise PipelineError("current M2 screening requires a project-relative path and SHA256")
        if sha256_bytes(current_view.read_bytes(screening_path)) != screening_hash.upper():
            raise PipelineError("current M2 screening differs from its manifest lock")
        screening = current_view.read_json(screening_path)
        if not isinstance(screening, dict):
            errors.append("M2 screening: current document must be an object")
    pilot = current_view.read_json("data/editorial/pilot-approval.json")
    style = current_view.read_json("data/editorial/style-freeze.json")
    units = (
        {path: current_view.read_json(path) for path in unit_members}
        if unit_members is not None else None
    )
    metadata = current_view.read_json(metadata_logical) if metadata_present else None
    documents = [
        ("termbase manifest", termbase_manifest), ("nomenclature manifest", nomenclature_manifest),
        ("pilot-approval", pilot), ("style-freeze", style),
        *((path, document) for path, document in (units or {}).items()),
    ]
    if metadata_present:
        documents.append((metadata_logical, metadata))
    for name, document in documents:
        if not isinstance(document, dict):
            errors.append(f"{name}: current document must be an object")
    guide = current_view.read_text("docs/editorial/translation-style-guide.md")
    taste = current_view.read_text("docs/editorial/taste-profile.md")
    effective_items = None
    local_successor_payloads = []
    current_item_uses = {}
    if "data/editorial/effective-items.json" in view_paths:
        effective_items = current_view.read_json("data/editorial/effective-items.json")
        if (not isinstance(effective_items, dict)
                or effective_items.get("schema") != "editorial-effective-items-v1"
                or not isinstance(effective_items.get("items"), list)):
            raise PipelineError("effective naming items require the complete current item view")
        item_ids, attachment_locks = set(), {}
        for item in effective_items["items"]:
            if (not isinstance(item, dict) or not isinstance(item.get("item_id"), str)
                    or not item["item_id"] or item["item_id"] in item_ids
                    or not isinstance(item.get("item_record"), dict)
                    or item["item_record"].get("item_id") != item["item_id"]
                    or not isinstance(item.get("bindings"), list)):
                raise PipelineError("effective naming item identity/bindings are inconsistent")
            item_ids.add(item["item_id"])
            for binding in item["bindings"]:
                if not isinstance(binding, dict) or not {"path", "sha256", "bytes"} <= binding.keys():
                    raise PipelineError("effective item requires exact current attachment bindings")
                lock = {key: binding[key] for key in ("sha256", "bytes")}
                name = binding["path"]
                if not isinstance(name, str):
                    raise PipelineError("effective attachment path must be a string")
                if name in attachment_locks and attachment_locks[name] != lock:
                    raise PipelineError("effective items disagree on a shared attachment version")
                attachment_locks[name] = lock
        for name, lock in attachment_locks.items():
            raw = current_view.read_bytes(name)
            if sha256_bytes(raw) != lock["sha256"] or len(raw) != lock["bytes"]:
                raise PipelineError("effective item attachment differs from its current view")
        successors = effective_items.get("local_successors", [])
        if not isinstance(successors, list):
            raise PipelineError("local successors must be an explicit list")
        current_payload_cache: dict[str, Any] = {}
        current_payload_lines: dict[str, list[int]] = {}
        for successor in successors:
            if not isinstance(successor, dict):
                raise PipelineError("local successor must be a complete object")
            current_refs = successor.get("current_payloads", [])
            if not isinstance(current_refs, list):
                raise PipelineError("current successor payload references must be a list")
            current_payloads, seen_paths = [], set()
            for ref in current_refs:
                if not isinstance(ref, dict) or set(ref) != {"path", "sha256", "bytes", "kind"}:
                    raise PipelineError("current successor payload requires path, SHA256, byte count and kind")
                name, digest, size, kind = (ref[key] for key in ("path", "sha256", "bytes", "kind"))
                if (not isinstance(name, str) or not name or "\\" in name or ":" in name or "\x00" in name
                        or any(part in {"", ".", ".."} for part in name.split("/"))
                        or PurePosixPath(name).is_absolute() or PureWindowsPath(name).drive
                        or PurePosixPath(name).as_posix() != name
                        or name.casefold() in seen_paths
                        or not isinstance(digest, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", digest)
                        or type(size) is not int or size < 0
                        or not isinstance(kind, str) or not kind.strip()):
                    raise PipelineError("current successor payload has an invalid/duplicate exact reference")
                seen_paths.add(name.casefold())
                suffix = PurePosixPath(name).suffix
                if suffix not in {".json", ".jsonl", ".md", ".txt"}:
                    raise PipelineError("current successor payload must be an explicitly typed JSON/JSONL/Markdown/text file")
                raw = current_view.read_bytes(name)
                if sha256_bytes(raw) != digest.upper() or len(raw) != size:
                    raise PipelineError("current successor payload differs from its current view lock")
                if name not in current_payload_cache:
                    if suffix == ".json":
                        current_payload_cache[name] = current_view.read_json(name)
                    elif suffix == ".jsonl":
                        # Legacy readable packets may separate JSON records
                        # with blank lines. Keep their locked physical locators;
                        # do not change the stricter actual-use asset reader.
                        if __package__:
                            from .editorial_delta import _json as parse_payload_json
                        else:
                            from editorial_delta import _json as parse_payload_json
                        records = [(index, parse_payload_json(line)) for index, line in
                                   enumerate(raw.splitlines(), start=1) if line.strip()]
                        current_payload_cache[name] = [record for _, record in records]
                        current_payload_lines[name] = [index for index, _ in records]
                    else:
                        # Decode the already-verified bytes without newline or
                        # BOM normalization. Readable literary evidence stays
                        # complete text, not a manufactured JSON judgment.
                        try:
                            current_payload_cache[name] = raw.decode("utf-8")
                        except UnicodeDecodeError as exc:
                            raise PipelineError("current successor text payload must be valid UTF-8") from exc
                # kind is display/context metadata, never an acceptance label.
                # Keep the whole document/record sequence, not an extracted
                # English name or a count. All reads remain in this one view.
                current_payloads.append({**ref, "content": current_payload_cache[name],
                                         **({"record_lines": current_payload_lines[name]} if suffix == ".jsonl" else {})})
            supplemental = successor.get("supplemental")
            if supplemental is None:
                if current_refs:
                    local_successor_payloads.append({
                        **{key: successor[key] for key in ("scope", "reports", "adjudication_text", "field_scope") if key in successor},
                        "current_payloads": current_payloads,
                    })
                continue
            if (not isinstance(supplemental, dict) or not isinstance(supplemental.get("paths"), dict)
                    or not isinstance(supplemental.get("bindings"), list)):
                raise PipelineError("local successor needs complete supplemental bindings")
            bindings = {}
            for ref in supplemental["bindings"]:
                if (not isinstance(ref, dict) or not {"path", "sha256", "bytes"} <= ref.keys()
                        or ref["path"] in bindings):
                    raise PipelineError("local successor has missing/duplicate payload bindings")
                raw = current_view.read_bytes(ref["path"])
                if sha256_bytes(raw) != ref["sha256"] or len(raw) != ref["bytes"]:
                    raise PipelineError("local successor payload differs from reviewed bytes")
                bindings[ref["path"]] = ref
            if (sha256_bytes(current_view.read_bytes("build/zh-critical.txt"))
                    != supplemental.get("critical_source_sha256")):
                raise PipelineError("local successor source dependency is stale")
            payload = {"scope": successor["scope"], "reports": successor["reports"],
                       "adjudication_text": successor["adjudication_text"]}
            if "field_scope" in successor:
                payload["field_scope"] = successor["field_scope"]
            if "current_payloads" in successor:
                payload["current_payloads"] = current_payloads
            for key in ("uses", "sources", "renderings"):
                name = supplemental["paths"].get(key)
                if name is not None and name not in bindings:
                    raise PipelineError("local successor payload is not bound to this version")
                rows = ((current_view.read_json(name) if key == "sources" else current_view.read_jsonl(name))
                        if name is not None else [])
                if key == "sources" and isinstance(rows, dict):
                    rows = rows.get("sources")
                if not isinstance(rows, list) or len(rows) != supplemental.get("counts", {}).get(key):
                    raise PipelineError("local successor payload is incomplete")
                payload[key] = rows
            local_successor_payloads.append(payload)
        for item in effective_items["items"]:
            if "current_reviewed_use_assets" in item["item_record"].get("actual_uses", {}):
                current_item_uses[item["item_id"]] = select_effective_item_uses(current_view, item)
            naming = item["item_record"].get("current_reviewed_naming")
            if isinstance(naming, dict):
                source_map = naming.get("source_bindings")
                n2 = naming.get("reviewed_delta", {}).get("n2", {})
                local = n2.get("source_reference")
                if not isinstance(local, str) or not isinstance(source_map, dict) or set(source_map) != {local} or research_sources is None:
                    raise PipelineError("current naming lacks its complete reviewed source binding")
                binding = source_map[local]
                if (not isinstance(binding, dict) or set(binding) != {"source_id", "reviewed_source", "origin"}
                        or not isinstance(binding["reviewed_source"], dict)
                        or set(binding["reviewed_source"]) != set(RESEARCH_SOURCE_HEADER)
                        or binding["reviewed_source"].get("source_id") != local):
                    raise PipelineError("current naming source lost its original complete proposal")
                origin = binding["origin"]
                if (not isinstance(origin, dict) or set(origin) != {"path", "sha256", "line_1_based"}
                        or type(origin["line_1_based"]) is not int or origin["line_1_based"] < 1):
                    raise PipelineError("current naming source lacks its exact original locator")
                raw = current_view.read_bytes(origin["path"])
                lines = raw.splitlines()
                if (sha256_bytes(raw) != origin["sha256"] or origin["line_1_based"] > len(lines)
                        or json.loads(lines[origin["line_1_based"] - 1]) != binding["reviewed_source"]):
                    raise PipelineError("current naming source differs from its locked origin")
                matches = [row for row in research_sources if row["source_id"] == binding["source_id"]]
                if matches != [{**binding["reviewed_source"], "source_id": binding["source_id"]}]:
                    raise PipelineError("current naming source differs from its current registry")
            directive = item["item_record"].get("actual_uses", {}).get("current_cultural_transfer_successor")
            if isinstance(directive, dict) and "current_asset_local_path" in directive:
                if directive.get("local_use_keys") == []:
                    if (directive.get("inherit_existing_assets_and_raw") is not True
                            or directive.get("item_selector") != item["item_id"]
                            or any(not isinstance(row, dict) or row.get("item_id") == item["item_id"]
                                   for row in current_view.read_jsonl(directive["current_asset_local_path"]))):
                        raise PipelineError("empty local-use inheritance conflicts with its current owner or records")
                    continue
                select_current_local_uses(current_view, directive["current_asset_local_path"],
                                          item["item_id"], directive.get("local_use_keys", []))
    current_view.verify()
    return {
        "version_id": current_view.version_id,
        "candidate_only": True,
        "formal_acceptance": False,
        "publishable": False,
        "termbase": termbase,
        "nomenclature": nomenclature,
        "research_sources": research_sources,
        "termbase_manifest": termbase_manifest,
        "nomenclature_manifest": nomenclature_manifest,
        "m2_screening": screening,
        "pilot_approval": pilot,
        "style_freeze": style,
        "style_guide": guide,
        "taste_profile": taste,
        "effective_items": effective_items,
        "local_successor_payloads": local_successor_payloads,
        "current_item_uses": current_item_uses,
        "translation_units": units,
        "metadata_translation": metadata,
        "translation_boundary": {
            "unit_members": unit_members,
            "metadata_present": metadata_present,
            "complete": unit_members is not None and metadata_present is not None,
        },
        "errors": errors,
    }


def _unique_nomenclature_ids(
    rows: Sequence[dict[str, str]],
    *,
    table_name: str,
    id_field: str,
    pattern: str,
    errors: list[str],
) -> dict[str, dict[str, str]]:
    owners: dict[str, dict[str, str]] = {}
    for row in rows:
        line_number = row["_line_number"]
        identifier = row.get(id_field, "")
        prefix = f"data/nomenclature/{table_name}.tsv:{line_number}"
        if not re.fullmatch(pattern, identifier):
            errors.append(f"{prefix}: invalid {id_field} {identifier!r}")
        elif identifier in owners:
            errors.append(f"{prefix}: duplicate {id_field} {identifier}")
        else:
            owners[identifier] = row
    return owners


def _load_m2_seed_obligations(
    path: Path, errors: list[str]
) -> list[dict[str, Any]]:
    """Load the immutable M2-time recall census.

    M3 is allowed to add canonical owners, aliases, and term variants.  Reading
    those mutable tables back into the M2 projection would make a lawful M3
    promotion retroactively invalidate the accepted Chinese milestone.
    """
    try:
        rows = _read_exact_tsv_rows(
            path,
            M2_SEED_OBLIGATION_HEADER,
            label="M2 frozen seed obligations",
            require_rows=True,
        )
    except PipelineError as exc:
        errors.append(str(exc))
        return []
    obligations: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for line_number, row in enumerate(rows, start=2):
        prefix = f"{path.name}:{line_number}"
        obligation_id = row["obligation_id"]
        if not obligation_id or obligation_id in seen_ids:
            errors.append(f"{prefix}: obligation_id must be unique and non-empty")
        seen_ids.add(obligation_id)
        allowed_kinds = {value for value in row["allowed_kinds"].split(";") if value}
        allowed_depths = {value for value in row["allowed_depths"].split(";") if value}
        if not row["zh_form"]:
            errors.append(f"{prefix}: zh_form is required")
        if not allowed_kinds or not allowed_kinds <= NOMENCLATURE_ITEM_KINDS:
            errors.append(f"{prefix}: allowed_kinds are invalid")
        if allowed_depths != {"A", "B", "C", "D"}:
            errors.append(f"{prefix}: allowed_depths must freeze A-D")
        owner_id = row["canonical_owner_id"] or None
        if owner_id is not None and not re.fullmatch(r"(?:ENT|TERM)-[0-9]{4}", owner_id):
            errors.append(f"{prefix}: invalid canonical_owner_id")
        obligations.append(
            {
                "obligation_id": obligation_id,
                "zh_form": row["zh_form"],
                "allowed_kinds": allowed_kinds,
                "allowed_depths": allowed_depths,
                "canonical_owner_id": owner_id,
            }
        )
    return obligations


def m3_item_promotion_projection(
    item_id: str,
    *,
    item_owners: dict[str, dict[str, str]],
    termbase_tables: dict[str, list[dict[str, str]]] | None,
) -> dict[str, Any]:
    item = item_owners.get(item_id, {})
    owner_id = item.get("canonical_owner_id", "")
    zh_form = item.get("zh_form", "")
    tables = termbase_tables or {}

    def clean(row: dict[str, str]) -> dict[str, str]:
        return {key: value for key, value in row.items() if key != "_line_number"}

    owner_rows: list[dict[str, str]] = []
    owner_table = ""
    if owner_id.startswith("ENT-"):
        owner_table = "entities"
        owner_rows = [row for row in tables.get("entities", []) if row.get("entity_id") == owner_id]
    elif owner_id.startswith("TERM-"):
        owner_table = "terms"
        owner_rows = [row for row in tables.get("terms", []) if row.get("term_id") == owner_id]
    aliases = [
        clean(row)
        for row in tables.get("aliases", [])
        if row.get("entity_id") == owner_id and row.get("zh_alias") == zh_form
    ]
    variants = [
        clean(row)
        for row in tables.get("term-variants", [])
        if row.get("term_id") == owner_id and row.get("zh_variant") == zh_form
    ]
    relations = [
        clean(row)
        for row in tables.get("relations", [])
        if owner_id
        and owner_id in {row.get("subject_entity_id"), row.get("object_entity_id")}
    ]
    return {
        "owner_id": owner_id,
        "owner_table": owner_table,
        "owner_rows": [clean(row) for row in owner_rows],
        "matching_alias_rows": sorted(aliases, key=lambda row: row.get("alias_id", "")),
        "matching_variant_rows": sorted(
            variants, key=lambda row: row.get("term_variant_id", "")
        ),
        "entity_relation_rows": sorted(
            relations, key=lambda row: row.get("relation_id", "")
        ),
    }


def nomenclature_item_subject_sha256(
    item_id: str,
    stage: str,
    *,
    item_owners: dict[str, dict[str, str]],
    tables: dict[str, list[dict[str, str]]],
    research_source_metadata: dict[str, dict[str, str]] | None = None,
    termbase_tables: dict[str, list[dict[str, str]]] | None = None,
) -> str:
    """Hash the stage-owned projection of one nomenclature item.

    Canonical termbase ownership is an M3 promotion fact.  Excluding it from
    M2 prevents a legitimate later owner assignment from rewriting accepted
    Chinese-only research.
    """
    item = item_owners.get(item_id, {})
    common_item_fields = [
        "item_id",
        "zh_form",
        "kind",
        "first_source_unit",
        "context_anchor",
        "depth",
        "cultural_density",
        "recurrence_scope",
        "mistranslation_risk",
        "source_status",
        "alignment_issue_ids",
        "notes",
    ]
    if stage == "M3":
        common_item_fields.extend(("research_status", "canonical_owner_id"))
    payload: dict[str, Any] = {
        "item": {field: item.get(field, "") for field in common_item_fields},
    }
    if stage == "M2":
        payload["forms"] = sorted(
            (
                governed_subject_payload(
                    {key: value for key, value in row.items() if key != "_line_number"},
                    exclude_status=True,
                )
                for row in tables["forms"]
                if row["item_id"] == item_id
            ),
            key=lambda row: row["form_id"],
        )
        payload["chinese_origins"] = sorted(
            (
                governed_subject_payload(
                    {key: value for key, value in row.items() if key != "_line_number"},
                    exclude_status=True,
                )
                for row in tables["chinese-origins"]
                if row["item_id"] == item_id
            ),
            key=lambda row: row["claim_id"],
        )
        chinese_name_fields = (
            "name_analysis_id",
            "item_id",
            "structure_type",
            "surname_zh",
            "given_name_zh",
            "literal_elements",
            "allusion_or_resonance",
            "relationship_scope",
            "disclosure_constraint",
            "notes",
        )
        payload["name_analysis"] = sorted(
            (
                {field: row[field] for field in chinese_name_fields}
                for row in tables["name-analysis"]
                if row["item_id"] == item_id
            ),
            key=lambda row: row["name_analysis_id"],
        )
    else:
        payload["english_precedents"] = sorted(
            (
                governed_subject_payload(
                    {key: value for key, value in row.items() if key != "_line_number"},
                    exclude_status=False,
                )
                for row in tables["english-precedents"]
                if row["item_id"] == item_id
            ),
            key=lambda row: row["precedent_id"],
        )
        payload["rendering_candidates"] = sorted(
            (
                governed_subject_payload(
                    {key: value for key, value in row.items() if key != "_line_number"},
                    exclude_status=False,
                )
                for row in tables["rendering-candidates"]
                if row["item_id"] == item_id
            ),
            key=lambda row: row["rendering_id"],
        )
        english_name_fields = (
            "name_analysis_id",
            "item_id",
            "pinyin_form",
            "recommended_strategy",
            "status",
            "notes",
        )
        payload["name_analysis"] = sorted(
            (
                {field: row[field] for field in english_name_fields}
                for row in tables["name-analysis"]
                if row["item_id"] == item_id
            ),
            key=lambda row: row["name_analysis_id"],
        )
        source_ids = {
            row["source_id"]
            for row in tables["english-precedents"]
            if row["item_id"] == item_id and row.get("source_id")
        }
        source_metadata = research_source_metadata or {}
        payload["research_sources"] = sorted(
            (
                {
                    key: value
                    for key, value in source_metadata[source_id].items()
                    if key != "_line_number"
                }
                for source_id in source_ids
                if source_id in source_metadata
            ),
            key=lambda row: row.get("source_id", ""),
        )
        payload["canonical_promotion"] = m3_item_promotion_projection(
            item_id,
            item_owners=item_owners,
            termbase_tables=termbase_tables,
        )
    return canonical_payload_sha256(payload)


def m2_n1_research_batches(
    item_owners: dict[str, dict[str, str]],
    dossier_rows: Sequence[dict[str, str]],
) -> list[dict[str, Any]]:
    """Return stable M2 packages declared by active ``dossiers.tsv`` rows."""
    members: defaultdict[str, set[str]] = defaultdict(set)
    for row in dossier_rows:
        item_id = row.get("item_id", "")
        if (
            row.get("stage") == "M2"
            and row.get("status") != "superseded"
            and item_id in item_owners
            and item_owners[item_id].get("research_status") != "deprecated"
            and row.get("research_batch_id", "").strip()
        ):
            members[row["research_batch_id"].strip()].add(item_id)
    return [
        {"batch_id": package_id, "item_ids": sorted(item_ids)}
        for package_id, item_ids in sorted(members.items())
    ]


def m2_n1_batch_subject_sha256(
    item_ids: Sequence[str],
    *,
    item_owners: dict[str, dict[str, str]],
    tables: dict[str, list[dict[str, str]]],
) -> str:
    return canonical_payload_sha256(
        [
            {
                "item_id": item_id,
                "item_subject_sha256": nomenclature_item_subject_sha256(
                    item_id,
                    "M2",
                    item_owners=item_owners,
                    tables=tables,
                ),
            }
            for item_id in sorted(set(item_ids))
        ]
    )


def m2_n1_batch_input_manifest_sha256(
    batch_id: str,
    item_ids: Sequence[str],
    *,
    item_owners: dict[str, dict[str, str]],
    tables: dict[str, list[dict[str, str]]],
) -> str:
    """Bind an N1 producer receipt to the governed batch inputs.

    This projection is intentionally Chinese-stage-only.  Later M3 owner and
    English-source additions therefore do not invalidate an accepted M2
    receipt, while any change to a member's Chinese literary payload does.
    """
    return canonical_payload_sha256(
        {
            "schema_version": 1,
            "stage": "M2",
            "batch_id": batch_id,
            "item_inputs": [
                {
                    "item_id": item_id,
                    "item_subject_sha256": nomenclature_item_subject_sha256(
                        item_id,
                        "M2",
                        item_owners=item_owners,
                        tables=tables,
                    ),
                }
                for item_id in sorted(set(item_ids))
            ],
        }
    )


def validate_m2_n1_batch_artifacts(
    *,
    batch: dict[str, Any],
    item_owners: dict[str, dict[str, str]],
    tables: dict[str, list[dict[str, str]]],
    receipts: dict[str, Any],
    producer_receipt_id: str,
    review_receipt_id: str,
    adjudication_receipt_id: str,
    dossier_path: str,
    subject_sha256: str,
) -> dict[str, Any]:
    errors: list[str] = []
    no_upstream_items: set[str] = set()
    by_id = receipts.get("by_id", {})
    producer_receipt = by_id.get(producer_receipt_id)
    review_receipt = by_id.get(review_receipt_id)
    adjudication_receipt = by_id.get(adjudication_receipt_id)
    if any(receipt is None for receipt in (producer_receipt, review_receipt, adjudication_receipt)):
        return {
            "errors": ["M2 N1 package artifacts cannot resolve the complete receipt chain"],
            "no_upstream_items": no_upstream_items,
        }
    assert producer_receipt is not None
    assert review_receipt is not None
    assert adjudication_receipt is not None
    expected_item_ids = list(batch["item_ids"])
    expected_input_sha256 = m2_n1_batch_input_manifest_sha256(
        batch["batch_id"],
        expected_item_ids,
        item_owners=item_owners,
        tables=tables,
    )
    if producer_receipt.get("input_sha256") != expected_input_sha256:
        errors.append(
            "producer input_sha256 does not match the current M2 N1 manifest"
        )

    producer, artifact_errors = _read_m1_json_artifact(
        dossier_path, label="M2 N1 producer dossier"
    )
    errors.extend(artifact_errors)
    if producer is not None:
        errors.extend(
            _required_object_keys(
                producer,
                M2_N1_PRODUCER_REQUIRED_KEYS,
                label="M2 N1 producer dossier",
            )
        )
        expected_root = {
            "schema_version": 1,
            "dossier_type": "m2-n1-research-batch",
            "stage": "M2",
            "batch_id": batch["batch_id"],
            "input_manifest_sha256": expected_input_sha256,
            "subject_sha256": subject_sha256,
        }
        for field_name, expected_value in expected_root.items():
            if producer.get(field_name) != expected_value:
                errors.append(f"M2 N1 producer {field_name} must be {expected_value!r}")
        indexed_records = _records_by_declared_item_set(
            producer.get("item_records"),
            expected_item_ids,
            label="M2 N1 producer item_records",
            errors=errors,
        )
        for item_id in sorted(set(expected_item_ids)):
            indexed = indexed_records.get(item_id)
            if indexed is None:
                continue
            index, record = indexed
            label = f"M2 N1 producer item_records[{index}]"
            errors.extend(
                _required_object_keys(
                    record, M2_N1_ITEM_RECORD_REQUIRED_KEYS, label=label
                )
            )
            expected_item_hash = nomenclature_item_subject_sha256(
                item_id, "M2", item_owners=item_owners, tables=tables
            )
            if record.get("item_subject_sha256") != expected_item_hash:
                errors.append(f"{label}.item_subject_sha256 has drifted")
            if "alignment_issue_ids" in record:
                expected_issue_ids = {
                    value
                    for value in item_owners[item_id]
                    .get("alignment_issue_ids", "")
                    .split(";")
                    if value
                }
                issue_ids = record.get("alignment_issue_ids")
                if (
                    not isinstance(issue_ids, list)
                    or any(not isinstance(value, str) for value in issue_ids)
                    or set(issue_ids) != expected_issue_ids
                    or len(issue_ids) != len(set(issue_ids))
                ):
                    errors.append(
                        f"{label}.alignment_issue_ids does not match the item"
                    )
            upstream = record.get("upstream_or_no_source")
            if upstream is not None:
                if not isinstance(upstream, dict):
                    errors.append(f"{label}.upstream_or_no_source must be an object")
                    continue
                disposition = upstream.get("disposition")
                if disposition not in M2_N1_UPSTREAM_DISPOSITIONS:
                    errors.append(
                        f"{label}.upstream_or_no_source has invalid disposition"
                    )
                if disposition in {"no-upstream-after-search", "unresolvable-source"}:
                    no_upstream_items.add(item_id)
                if item_owners[item_id].get("source_status") == "unresolvable-source":
                    if disposition != "unresolvable-source":
                        errors.append(
                            f"{label} must preserve the bounded source uncertainty"
                        )
                elif disposition == "unresolvable-source":
                    errors.append(
                        f"{label} may use unresolvable-source only for a matching item"
                    )

    review, artifact_errors = _read_m1_json_artifact(
        review_receipt.get("output_path", ""), label="M2 N1 counter-review"
    )
    errors.extend(artifact_errors)
    if review is not None:
        errors.extend(
            _required_object_keys(
                review,
                M2_N1_REVIEW_REQUIRED_KEYS,
                label="M2 N1 counter-review",
            )
        )
        expected_root = {
            "schema_version": 1,
            "dossier_type": "m2-n1-research-counter-review",
            "stage": "M2",
            "batch_id": batch["batch_id"],
            "producer_receipt_id": producer_receipt_id,
            "producer_output_sha256": producer_receipt["output_sha256"],
            "subject_sha256": subject_sha256,
        }
        for field_name, expected_value in expected_root.items():
            if review.get(field_name) != expected_value:
                errors.append(f"M2 N1 review {field_name} must be {expected_value!r}")
        indexed_records = _records_by_declared_item_set(
            review.get("item_reviews"),
            expected_item_ids,
            label="M2 N1 review item_reviews",
            errors=errors,
        )
        for item_id in sorted(set(expected_item_ids)):
            indexed = indexed_records.get(item_id)
            if indexed is None:
                continue
            index, record = indexed
            label = f"M2 N1 review item_reviews[{index}]"
            errors.extend(
                _required_object_keys(
                    record, M2_N1_ITEM_REVIEW_REQUIRED_KEYS, label=label
                )
            )
            expected_hash = nomenclature_item_subject_sha256(
                item_id, "M2", item_owners=item_owners, tables=tables
            )
            if record.get("item_subject_sha256") != expected_hash:
                errors.append(
                    f"{label}.item_subject_sha256 does not match the governed item"
                )
            if record.get("recommendation") not in {
                "accepted",
                "rework-required",
                "unresolved",
            }:
                errors.append(
                    f"{label}.recommendation must record an independent review disposition"
                )

    adjudication, artifact_errors = _read_m1_json_artifact(
        adjudication_receipt.get("output_path", ""), label="M2 N1 adjudication"
    )
    errors.extend(artifact_errors)
    if adjudication is not None:
        errors.extend(
            _required_object_keys(
                adjudication,
                M2_N1_ADJUDICATION_REQUIRED_KEYS,
                label="M2 N1 adjudication",
            )
        )
        expected_root = {
            "schema_version": 1,
            "dossier_type": "m2-n1-research-adjudication",
            "stage": "M2",
            "batch_id": batch["batch_id"],
            "producer_receipt_id": producer_receipt_id,
            "review_receipt_id": review_receipt_id,
            "review_output_sha256": review_receipt["output_sha256"],
            "subject_sha256": subject_sha256,
            "disposition": "accepted",
        }
        for field_name, expected_value in expected_root.items():
            if adjudication.get(field_name) != expected_value:
                errors.append(f"M2 N1 adjudication {field_name} must be {expected_value!r}")
        indexed_records = _records_by_declared_item_set(
            adjudication.get("item_adjudications"),
            expected_item_ids,
            label="M2 N1 adjudication item_adjudications",
            errors=errors,
        )
        for item_id in sorted(set(expected_item_ids)):
            indexed = indexed_records.get(item_id)
            if indexed is None:
                continue
            index, record = indexed
            label = f"M2 N1 adjudication item_adjudications[{index}]"
            errors.extend(
                _required_object_keys(
                    record, M2_N1_ITEM_ADJUDICATION_REQUIRED_KEYS, label=label
                )
            )
            expected_hash = nomenclature_item_subject_sha256(
                item_id, "M2", item_owners=item_owners, tables=tables
            )
            for field_name, expected_value in {
                "item_subject_sha256": expected_hash,
                "disposition": "accepted",
            }.items():
                if record.get(field_name) != expected_value:
                    errors.append(
                        f"{label}.{field_name} does not match the governed item"
                    )
    return {"errors": errors, "no_upstream_items": no_upstream_items}


def m3_n2n4_batches(
    item_owners: dict[str, dict[str, str]],
    dossier_rows: Sequence[dict[str, str]],
) -> list[dict[str, Any]]:
    """Return stable M3 literary packages declared by active dossier rows."""
    members: defaultdict[str, set[str]] = defaultdict(set)
    for row in dossier_rows:
        item_id = row.get("item_id", "")
        if (
            row.get("stage") == "M3"
            and row.get("status") != "superseded"
            and item_id in item_owners
            and item_owners[item_id].get("research_status") != "deprecated"
            and row.get("research_batch_id", "").strip()
        ):
            members[row["research_batch_id"].strip()].add(item_id)
    return [
        {"batch_id": package_id, "item_ids": sorted(item_ids)}
        for package_id, item_ids in sorted(members.items())
    ]


def m3_n2n4_batch_subject_sha256(
    item_ids: Sequence[str],
    *,
    item_owners: dict[str, dict[str, str]],
    tables: dict[str, list[dict[str, str]]],
    research_source_metadata: dict[str, dict[str, str]],
    termbase_tables: dict[str, list[dict[str, str]]],
) -> str:
    return canonical_payload_sha256(
        [
            {
                "item_id": item_id,
                "item_subject_sha256": nomenclature_item_subject_sha256(
                    item_id,
                    "M3",
                    item_owners=item_owners,
                    tables=tables,
                    research_source_metadata=research_source_metadata,
                    termbase_tables=termbase_tables,
                ),
            }
            for item_id in sorted(set(item_ids))
        ]
    )


def m3_n2n4_batch_input_manifest_sha256(
    batch_id: str,
    item_ids: Sequence[str],
    *,
    item_owners: dict[str, dict[str, str]],
    tables: dict[str, list[dict[str, str]]],
    m2_snapshot_path: Path = M2_NOMENCLATURE_SNAPSHOT_PATH,
    _m2_acceptance_reuse: tuple[M3M2AcceptanceReuseProof, object] | None = None,
    _current_critical_sha256: str | None = None,
) -> str:
    snapshot = load_json(m2_snapshot_path)
    if _m2_acceptance_reuse is not None:
        proof, scope = _m2_acceptance_reuse
        code_paths = (
            Path(__file__),
            Path(_pipeline_governance.__file__),
            Path(_m2_recall_projection.__file__),
            Path(__file__).with_name("m2_recovery_successor.py"),
        )
        try:
            require_current_m3_m2_reuse(
                proof,
                scope=scope,
                snapshot_path=m2_snapshot_path,
                current_critical_sha256=_current_critical_sha256 or "",
                code_paths=code_paths,
            )
        except M3M2AcceptanceReuseError as exc:
            raise PipelineError(f"M3 M2 acceptance reuse rejected: {exc}") from exc
    elif snapshot.get("schema_version") == 2:
        require_m2_external_acceptance_for_m3(m2_snapshot_path)
    if snapshot.get("status") != "captured":
        raise PipelineError("M3 input manifest requires the captured M2 snapshot")
    return canonical_payload_sha256(
        {
            "schema_version": 1,
            "stage": "M3",
            "batch_id": batch_id,
            "m2_snapshot_sha256": sha256_bytes(m2_snapshot_path.read_bytes()),
            "m2_chinese_projection_sha256": snapshot.get(
                "chinese_projection_sha256"
            ),
            "item_inputs": [
                {
                    "item_id": item_id,
                    "m2_item_subject_sha256": nomenclature_item_subject_sha256(
                        item_id,
                        "M2",
                        item_owners=item_owners,
                        tables=tables,
                    ),
                }
                for item_id in sorted(set(item_ids))
            ],
        }
    )


def _validate_m3_promotion_representation(
    declaration: Any,
    *,
    item: dict[str, str],
    approved_renderings: list[dict[str, str]],
    termbase_tables: dict[str, list[dict[str, str]]],
    producer_task_id: str,
    label: str,
    nomenclature_tables: dict[str, list[dict[str, str]]] | None = None,
    item_record: dict[str, Any] | None = None,
    producer_attachments: list[dict[str, Any]] | None = None,
) -> list[str]:
    """Check exact literary bindings, never infer a relation from spelling."""
    if not isinstance(declaration, dict):
        return [f"{label} must be an object"]
    errors: list[str] = []
    owner_id = item.get("canonical_owner_id", "")
    owner_table, id_field, zh_field = (
        ("terms", "term_id", "zh") if owner_id.startswith("TERM-")
        else ("entities", "entity_id", "zh_canonical")
        if owner_id.startswith("ENT-") else ("", "", "")
    )
    owners = [
        row for row in termbase_tables.get(owner_table, [])
        if row.get(id_field) == owner_id
    ]
    if len(owners) != 1 or owners[0].get("status") != "approved":
        errors.append(f"{label} requires one approved owner of the declared type")
    if len(approved_renderings) != 1:
        errors.append(f"{label} requires one approved rendering for this item")
    owner = owners[0] if len(owners) == 1 else {}
    rendering = approved_renderings[0] if len(approved_renderings) == 1 else {}
    def declared_value(field_name: str, alternate: str | None = None) -> Any:
        fields = [key for key in (field_name, alternate) if key and key in declaration]
        if len(fields) == 2 and declaration[fields[0]] != declaration[fields[1]]:
            errors.append(f"{label}.{field_name} conflicts with {alternate}")
        return declaration.get(fields[0]) if fields else None

    for field_name, expected_value in {
        "item_id": item.get("item_id"),
        "item_zh_form": item.get("zh_form"),
        "canonical_owner_id": owner_id,
        "owner_zh_form": owner.get(zh_field),
        "owner_english_preferred": owner.get("en_preferred"),
        "selected_rendering_id": rendering.get("rendering_id"),
        "selected_english_form": rendering.get("english_form"),
        "producer_task_id": producer_task_id,
    }.items():
        alternate = {
            "owner_zh_form": "canonical_owner_zh",
            "owner_english_preferred": "canonical_owner_english_form",
        }.get(field_name)
        if not isinstance(expected_value, str) or declared_value(field_name, alternate) != expected_value:
            errors.append(f"{label}.{field_name} does not match the governed item/owner/rendering/producer")
    # Presence is a transport requirement. Literary adequacy belongs to P/C/A;
    # no relationship enum, length threshold, or automatic grammar rule applies.
    for field_name, alternate in (
        ("relation", "relation_type"),
        ("literary_reason", "literary_disposition"),
        ("conditions_and_limits", "applicability"),
    ):
        value = declared_value(field_name, alternate)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{label}.{field_name} must explicitly record the literary judgment")
    # A declared structural relation must reach the actual governed row. The
    # prefixes select existing table schemas, not literary relationship enums.
    if any(key in declaration for key in ("relation_id", "representation_kind", "conditional_carrier_key")):
        relation_id = declaration.get("relation_id")
        if not isinstance(declaration.get("representation_kind"), str) or not declaration["representation_kind"].strip():
            errors.append(f"{label}.representation_kind must retain the explicit P expression")
        anchor = declaration.get("source_anchor")
        if not isinstance(anchor, str) or not re.fullmatch(r"[A-Z]+-[0-9]{6}-P[0-9]{4}", anchor):
            errors.append(f"{label}.source_anchor is not an exact paragraph anchor")
        if isinstance(relation_id, str) and relation_id.startswith("TERMVAR-"):
            relations = [row for row in termbase_tables.get("term-variants", [])
                         if row.get("term_variant_id") == relation_id]
            expected_relation = {
                "term_id": owner_id, "zh_variant": item.get("zh_form"),
                "relation_type": declared_value("relation", "relation_type"),
                "first_source_unit": anchor.rsplit("-P", 1)[0] if isinstance(anchor, str) else None,
                "status": "approved",
            }
            if (not owner_id.startswith("TERM-") or len(relations) != 1
                    or any(relations[0].get(key) != value for key, value in expected_relation.items())
                    or declaration.get("relation_zh_form") != item.get("zh_form")
                    or anchor != item.get("context_anchor")):
                errors.append(f"{label}.relation_id does not bind the exact approved TERMVAR/item/owner/anchor")
        elif isinstance(relation_id, str) and relation_id.startswith("FORM-"):
            relations = [row for row in (nomenclature_tables or {}).get("forms", [])
                         if row.get("form_id") == relation_id]
            expected_relation = {
                "item_id": item.get("item_id"), "zh_form": owner.get(zh_field),
                "relation_type": declared_value("relation", "relation_type"),
                "context_anchor": anchor,
            }
            if (len(relations) != 1
                    or any(relations[0].get(key) != value for key, value in expected_relation.items())
                    or declaration.get("relation_zh_form") != owner.get(zh_field)):
                errors.append(f"{label}.relation_id does not bind the exact FORM/item/owner/anchor")
            carrier_key = {"item_id": item.get("item_id"), "form_id": relation_id, "source_anchor": anchor}
            if declaration.get("conditional_carrier_key") != carrier_key:
                errors.append(f"{label}.conditional_carrier_key does not match the exact FORM binding")
            uses = (item_record or {}).get("actual_uses")
            carrier = uses.get("conditional_carrier") if isinstance(uses, dict) else None
            if not isinstance(carrier, dict):
                errors.append(f"{label}.conditional_carrier is missing")
            else:
                for key, value in {
                    "item_id": item.get("item_id"), "english_main_lexeme": rendering.get("english_form"),
                    "producer_task_id": producer_task_id,
                }.items():
                    if carrier.get(key) != value:
                        errors.append(f"{label}.conditional_carrier.{key} has drifted")
                forms = carrier.get("conditional_forms")
                forms = forms if isinstance(forms, list) else []
                matches = [row for row in forms if isinstance(row, dict) and row.get("form_id") == relation_id]
                expected_form = {
                    **carrier_key, "form": owner.get("en_preferred"), "zh_form": owner.get(zh_field),
                    "canonical_owner_id": owner_id, "canonical_zh": owner.get(zh_field),
                    "canonical_english": owner.get("en_preferred"),
                }
                expected_form.pop("item_id")
                if (len(matches) != 1 or any(matches[0].get(key) != value for key, value in expected_form.items())
                        or not isinstance(matches[0].get("condition"), str) or not matches[0]["condition"].strip()
                        or not isinstance(matches[0].get("relation"), str) or not matches[0]["relation"].strip()
                        or not isinstance(carrier.get("local_limit"), str) or not carrier["local_limit"].strip()):
                    errors.append(f"{label}.conditional_carrier must retain the exact form and explicit conditions")
                # The inline carrier must equal its actual hash-locked JSONL
                # attachment row; a summary or a side draft cannot substitute.
                attachments = [ref for ref in (producer_attachments or []) if isinstance(ref, dict)
                               and isinstance(ref.get("formal_target_path"), str)
                               and Path(ref["formal_target_path"]).name == "conditional-forms-and-local-limits.jsonl"]
                if len(attachments) != 1:
                    errors.append(f"{label}.conditional_carrier requires one locked attachment")
                else:
                    try:
                        ref = attachments[0]
                        path = _m2_locked_reference({"path": ref["formal_target_path"], "sha256": ref.get("sha256")})
                        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
                        matches = [row for row in rows if isinstance(row, dict) and row.get("item_id") == item.get("item_id")]
                        if len(matches) != 1 or matches[0] != carrier:
                            errors.append(f"{label}.conditional_carrier differs from the locked attachment row")
                    except (PipelineError, OSError, ValueError) as exc:
                        errors.append(f"{label}.conditional_carrier attachment: {exc}")
        else:
            errors.append(f"{label}.relation_id has no supported structural table binding")
    evidence = declaration.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        errors.append(f"{label}.evidence must contain locked references")
    else:
        for index, reference in enumerate(evidence):
            try:
                # Keep optional locators and literary text in the locked P;
                # use the existing workspace-relative attachment hash check.
                _m2_locked_reference({
                    key: reference.get(key) for key in ("path", "sha256")
                } if isinstance(reference, dict) else reference)
            except (PipelineError, OSError) as exc:
                errors.append(f"{label}.evidence[{index}]: {exc}")
    return errors


def _is_chinese_orthographic_reference(source: dict[str, str] | None) -> bool:
    """Metadata eligibility only; the accepted exact N2 route decides its use."""
    return bool(
        source
        and source.get("language", "").split("-", 1)[0] == "zh"
        and source.get("tier") in {"authoritative-reference", "institutional-terminology"}
        and source.get("source_kind") == "institutional-reference"
        and source.get("authority_level") == "institutional"
    )


def _m3_locked_inherited_item_context(
    producer: dict[str, Any], producer_receipt: dict[str, Any],
    receipts: dict[str, Any], receipt_path: Path | None,
) -> dict[str, Any]:
    """Resolve one explicitly adopted prior P, not an identity allowlist.

    This is a local binding check only. The public artifact validator must
    still validate the actual current P/C/A before exporting any interface.
    """
    current_author = producer_receipt.get("task_id")
    if producer.get("producer_task_id") != current_author:
        raise PipelineError("current P author does not match its receipt")
    confirmations = [producer.get(key) for key in (
        "current_producer_confirmation", "actual_producer_confirmation", "producer_confirmation"
    )]
    confirmed = False
    for value in confirmations:
        if not isinstance(value, dict):
            continue
        identity_matches = value.get("task_id", current_author) == current_author
        full_context = value.get("context_policy", producer.get("context_policy")) == "full-context"
        explicit = any(value.get(key) is True for key in (
            "confirmed", "item_records_and_all_governed_values_unchanged_from_exact_input",
            "no_literary_payload_changed_in_this_signature",
        ))
        digest = value.get("exact_unsigned_input_sha256", value.get("exact_mechanical_input_sha256"))
        confirmed |= bool(identity_matches and full_context and explicit
                          and isinstance(digest, str) and re.fullmatch(r"[A-F0-9]{64}", digest))
    inherited = producer.get("final_binding_and_inheritance")
    if (not confirmed or not isinstance(inherited, dict)
            or inherited.get("unchanged_valid_literary_reasoning_and_all_voice_conditions_directly_inherited") is not True):
        raise PipelineError("current P does not explicitly confirm the unchanged inherited carrier")
    reference = inherited.get("actual_prior_P")
    prior_path = _m2_locked_reference({key: reference.get(key) for key in ("path", "sha256")}
                                      if isinstance(reference, dict) else reference)
    prior = load_json(prior_path)
    if (not isinstance(prior, dict) or prior.get("batch_id") != producer.get("batch_id")
            or prior.get("stage") != "M3" or not isinstance(prior.get("item_records"), list)):
        raise PipelineError("locked prior P is not the same M3 package")
    registry_rows = _read_exact_tsv_rows(
        receipt_path or TASK_RECEIPTS_PATH, TASK_RECEIPT_HEADER,
        label="M3 inherited carrier receipt registry", require_rows=True,
    )
    matches = [row for row in registry_rows if row["role"] == "producer"
               and row["stage"] == "M3" and row["scope_id"] == producer.get("batch_id")
               and row["output_path"] == reference.get("path")
               and row["output_sha256"] == reference.get("sha256")]
    if len(matches) != 1 or matches[0]["status"] not in {"completed", "superseded"}:
        raise PipelineError("locked prior P does not resolve one actual historical producer receipt")
    historical = matches[0]
    supplied = receipts.get("by_id", {}).get(historical["receipt_id"], {})
    if any(supplied.get(key) != historical[key] for key in TASK_RECEIPT_HEADER):
        raise PipelineError("historical producer differs from the actual receipt registry")
    witnessed = inherited.get("actual_prior_receipts_not_new_signatures")
    immutable = set(TASK_RECEIPT_HEADER) - {"status", "notes"}
    if (not isinstance(witnessed, list) or not any(
            isinstance(row, dict) and all(row.get(key) == historical[key] for key in immutable)
            for row in witnessed)):
        raise PipelineError("current P does not identify the exact historical producer responsibility")
    if prior.get("producer_task_id") != historical["task_id"]:
        raise PipelineError("locked prior P author differs from its historical receipt")
    records = prior["item_records"]
    by_item = {row.get("item_id"): row for row in records if isinstance(row, dict)}
    if len(by_item) != len(records):
        raise PipelineError("locked prior P contains missing or duplicate item IDs")
    return {"author": historical["task_id"], "records": by_item}


def _m3_inherited_item_carrier_author(
    context: dict[str, Any], record: dict[str, Any],
    field_path: tuple[str, ...], declared_author: Any,
) -> str:
    """Require an exact unchanged carrier and its real signed prior author."""
    prior = context["records"].get(record.get("item_id"))
    if (not isinstance(prior, dict) or declared_author != context["author"]
            or record.get("selected_rendering_id") != prior.get("selected_rendering_id")):
        raise PipelineError("inherited carrier does not bind the exact prior item/REND/author")
    current_value: Any = record
    old_value: Any = prior
    for key in field_path:
        current_value = current_value.get(key) if isinstance(current_value, dict) else None
        old_value = old_value.get(key) if isinstance(old_value, dict) else None
    if current_value is None or current_value != old_value:
        raise PipelineError("inherited carrier differs from the hash-locked prior P")
    if field_path == ("n4_system_review", "promotion_representation"):
        current_uses, old_uses = record.get("actual_uses"), prior.get("actual_uses")
        if any(value is not None and not isinstance(value, dict) for value in (current_uses, old_uses)):
            raise PipelineError("inherited actual-use carrier must remain an object")
        current_carrier = current_uses.get("conditional_carrier") if isinstance(current_uses, dict) else None
        old_carrier = old_uses.get("conditional_carrier") if isinstance(old_uses, dict) else None
        if current_carrier != old_carrier:
            raise PipelineError("inherited conditional carrier differs from the hash-locked prior P")
    return context["author"]


def _validate_m3_pinyin_source_applications(
    n2: dict[str, Any], *, item: dict[str, str],
    approved_renderings: list[dict[str, str]], precedents: list[dict[str, str]],
    source_metadata: dict[str, dict[str, str]], expected_author: str,
    orthographic_source_ids: set[str], label: str,
) -> list[str]:
    """Bind the actual structured N2 application; never invent justification."""
    applications = n2.get("source_applications")
    if not isinstance(applications, list) or not applications:
        return [f"{label}.source_applications must retain explicit source applications"]
    errors: list[str] = []
    if len(approved_renderings) != 1:
        errors.append(f"{label}.source_applications requires one exact approved REND")
    selected = approved_renderings[0] if len(approved_renderings) == 1 else {}
    seen: set[str] = set()
    covered: set[str] = set()
    for index, app in enumerate(applications):
        prefix = f"{label}.source_applications[{index}]"
        if not isinstance(app, dict):
            errors.append(f"{prefix} must be an object")
            continue
        source_id, precedent_id = app.get("source_id"), app.get("precedent_id")
        source = source_metadata.get(source_id, {}) if isinstance(source_id, str) else {}
        matches = [row for row in precedents if row.get("precedent_id") == precedent_id]
        if (not isinstance(precedent_id, str) or precedent_id in seen or len(matches) != 1
                or source_id not in orthographic_source_ids or not _is_chinese_orthographic_reference(source)):
            errors.append(f"{prefix} does not bind one distinct eligible orthographic ENPR/source")
        seen.add(precedent_id if isinstance(precedent_id, str) else "")
        row = matches[0] if len(matches) == 1 else {}
        for key, expected in {
            "item_id": item.get("item_id"), "producer_task_id": expected_author,
            "english_form": selected.get("english_form"), "source_language": source.get("language"),
            "source_kind": source.get("source_kind"), "accessed_at": source.get("accessed_at"),
            "existing_evidence_type": "analytical-equivalent", "N2_disposition": "proper-name-pinyin-route",
        }.items():
            if not isinstance(expected, str) or app.get(key) != expected:
                errors.append(f"{prefix}.{key} does not match the exact item/REND/source/author")
        if (row.get("item_id") != item.get("item_id") or row.get("english_form") != selected.get("english_form")
                or row.get("source_id") != source_id or row.get("status") != "verified"
                or row.get("evidence_type") != "analytical-equivalent"):
            errors.append(f"{prefix} differs from the actual verified analytical ENPR")
        retained = app.get("retain_source_ids")
        if (not isinstance(retained, list) or any(not isinstance(value, str) for value in retained)
                or len(retained) != len(set(retained)) or set(retained) != set(n2.get("source_ids", []))
                or app.get("ENPR_row_unchanged") is not True):
            errors.append(f"{prefix} must preserve the exact declared source set and ENPR")
        for key in ("source_role", "application", "not_claimed", "source_locator", "access_claim"):
            if not isinstance(app.get(key), str) or not app[key].strip():
                errors.append(f"{prefix}.{key} must retain the explicit source use and limits")
        if isinstance(source_id, str):
            covered.add(source_id)
    if covered != orthographic_source_ids:
        errors.append(f"{label}.source_applications does not cover the exact orthographic source set")
    return errors


def validate_m3_n2n4_batch_artifacts(
    *,
    batch: dict[str, Any],
    item_owners: dict[str, dict[str, str]],
    tables: dict[str, list[dict[str, str]]],
    research_source_metadata: dict[str, dict[str, str]],
    termbase_tables: dict[str, list[dict[str, str]]],
    receipts: dict[str, Any],
    producer_receipt_id: str,
    review_receipt_id: str,
    adjudication_receipt_id: str,
    dossier_path: str,
    subject_sha256: str,
    m2_snapshot_path: Path = M2_NOMENCLATURE_SNAPSHOT_PATH,
    receipt_path: Path | None = None,
    _m2_acceptance_reuse: tuple[M3M2AcceptanceReuseProof, object] | None = None,
    _current_critical_sha256: str | None = None,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    by_id = receipts.get("by_id", {})
    producer_receipt = by_id.get(producer_receipt_id)
    review_receipt = by_id.get(review_receipt_id)
    adjudication_receipt = by_id.get(adjudication_receipt_id)
    if any(
        receipt is None
        for receipt in (producer_receipt, review_receipt, adjudication_receipt)
    ):
        return {
            "errors": ["M3 package artifacts cannot resolve the complete receipt chain"],
            "warnings": warnings,
        }
    assert producer_receipt is not None
    assert review_receipt is not None
    assert adjudication_receipt is not None
    if any(
        _receipt_output_path_is_staging(receipt["output_path"])
        for receipt in (producer_receipt, review_receipt, adjudication_receipt)
    ):
        errors.append("M3 accepted package artifacts must not remain under staging")

    item_ids = list(batch["item_ids"])
    expected_input_sha256 = m3_n2n4_batch_input_manifest_sha256(
        batch["batch_id"],
        item_ids,
        item_owners=item_owners,
        tables=tables,
        m2_snapshot_path=m2_snapshot_path,
        _m2_acceptance_reuse=_m2_acceptance_reuse,
        _current_critical_sha256=_current_critical_sha256,
    )
    item_subjects = {
        item_id: nomenclature_item_subject_sha256(
            item_id,
            "M3",
            item_owners=item_owners,
            tables=tables,
            research_source_metadata=research_source_metadata,
            termbase_tables=termbase_tables,
        )
        for item_id in item_ids
    }
    m2_item_subjects = {
        item_id: nomenclature_item_subject_sha256(
            item_id, "M2", item_owners=item_owners, tables=tables
        )
        for item_id in item_ids
    }
    renderings_by_item: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
    precedents_by_item: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
    for row in tables["rendering-candidates"]:
        renderings_by_item[row["item_id"]].append(row)
    for row in tables["english-precedents"]:
        precedents_by_item[row["item_id"]].append(row)

    promotion_representations: dict[str, dict[str, Any]] = {}
    pinyin_source_routes: dict[str, dict[str, Any]] = {}
    inherited_interface_ids: set[str] = set()
    inherited_context: dict[str, Any] | None = None
    review_records: dict[str, tuple[int, dict[str, Any]]] = {}
    adjudication_records: dict[str, tuple[int, dict[str, Any]]] = {}
    producer, artifact_errors = _read_m1_json_artifact(
        dossier_path, label="M3 N2-N4 producer dossier"
    )
    errors.extend(artifact_errors)
    if producer is not None:
        if producer_receipt.get("input_sha256") != expected_input_sha256:
            try:
                expected_input_sha256 = _m3_inherited_m2_input_sha256(
                    producer=producer, producer_receipt=producer_receipt,
                    review_receipt=review_receipt, adjudication_receipt=adjudication_receipt,
                    batch_id=batch["batch_id"], receipts=receipts, snapshot_path=m2_snapshot_path,
                    tables=tables, research_source_metadata=research_source_metadata,
                    item_inputs=[{"item_id": item_id, "m2_item_subject_sha256": m2_item_subjects[item_id]}
                                 for item_id in sorted(set(item_ids))],
                )
            except (PipelineError, OSError, ValueError, KeyError, TypeError) as exc:
                errors.append(f"producer input_sha256 does not match the current M2-bound M3 manifest: {exc}")
        def inherited_author(record: dict[str, Any], field_path: tuple[str, ...], author: Any) -> str:
            nonlocal inherited_context
            if inherited_context is None:
                inherited_context = _m3_locked_inherited_item_context(
                    producer, producer_receipt, receipts, receipt_path,
                )
            return _m3_inherited_item_carrier_author(inherited_context, record, field_path, author)

        errors.extend(
            _required_object_keys(
                producer,
                M3_N2N4_PRODUCER_REQUIRED_KEYS,
                label="M3 N2-N4 producer dossier",
            )
        )
        expected_root = {
            "schema_version": 1,
            "dossier_type": "m3-n2-n4-naming-batch",
            "stage": "M3",
            "batch_id": batch["batch_id"],
            "input_manifest_sha256": expected_input_sha256,
            "subject_sha256": subject_sha256,
        }
        for field_name, expected_value in expected_root.items():
            if producer.get(field_name) != expected_value:
                errors.append(f"M3 producer {field_name} must be {expected_value!r}")
        indexed_records = _records_by_declared_item_set(
            producer.get("item_records"),
            item_ids,
            label="M3 producer item_records",
            errors=errors,
        )
        for item_id in sorted(set(item_ids)):
            indexed = indexed_records.get(item_id)
            if indexed is None:
                continue
            index, record = indexed
            label = f"M3 producer item_records[{index}]"
            errors.extend(
                _required_object_keys(
                    record, M3_N2N4_ITEM_RECORD_REQUIRED_KEYS, label=label
                )
            )
            for field_name, expected_value in {
                "m2_item_subject_sha256": m2_item_subjects[item_id],
                "item_subject_sha256": item_subjects[item_id],
            }.items():
                if record.get(field_name) != expected_value:
                    errors.append(f"{label}.{field_name} has drifted")

            n2 = record.get("n2_correspondence")
            if n2 is not None:
                if not isinstance(n2, dict):
                    errors.append(f"{label}.n2_correspondence must be an object")
                else:
                    disposition = n2.get("disposition")
                    if disposition is not None and disposition not in M3_N2_DISPOSITIONS:
                        errors.append(
                            f"{label}.n2_correspondence has invalid disposition"
                        )
                    source_ids = n2.get("source_ids", [])
                    if not isinstance(source_ids, list) or any(
                        not isinstance(source_id, str) or not source_id
                        for source_id in (
                            source_ids if isinstance(source_ids, list) else []
                        )
                    ):
                        errors.append(
                            f"{label}.n2_correspondence.source_ids must be a string array"
                        )
                        source_ids = []
                    elif len(source_ids) != len(set(source_ids)):
                        errors.append(
                            f"{label}.n2_correspondence.source_ids contains duplicates"
                        )
                    unknown_source_ids = set(source_ids) - set(
                        research_source_metadata
                    )
                    if unknown_source_ids:
                        errors.append(
                            f"{label}.n2_correspondence cites unknown source IDs"
                        )
                    qualified_source_ids = {
                        source_id
                        for source_id in source_ids
                        if source_id in research_source_metadata
                        and research_source_metadata[source_id]["tier"]
                        in PROFESSIONAL_ENGLISH_SOURCE_TIERS
                        and research_source_metadata[source_id]["source_kind"]
                        in PROFESSIONAL_SOURCE_KINDS
                        and research_source_metadata[source_id]["authority_level"]
                        in {"scholarly", "institutional"}
                        and (
                            research_source_metadata[source_id]["language"]
                            == "multilingual"
                            or research_source_metadata[source_id]["language"].split(
                                "-", 1
                            )[0]
                            == "en"
                        )
                    }
                    orthographic_source_ids = {
                        row["source_id"] for row in precedents_by_item[item_id]
                        if row["status"] == "verified"
                        and row["evidence_type"] == "analytical-equivalent"
                        and row["source_id"] in source_ids
                        and _is_chinese_orthographic_reference(research_source_metadata.get(row["source_id"]))
                    } if disposition == "proper-name-pinyin-route" else set()
                    if orthographic_source_ids:
                        justification = n2.get("justification")
                        if not isinstance(justification, str) or not justification.strip():
                            try:
                                apps = n2.get("source_applications")
                                authors = {app.get("producer_task_id") for app in apps if isinstance(app, dict)} if isinstance(apps, list) else set()
                                if len(authors) != 1:
                                    raise PipelineError("structured source applications do not identify one inherited producer")
                                author = inherited_author(record, ("n2_correspondence",), next(iter(authors)))
                                application_errors = _validate_m3_pinyin_source_applications(
                                    n2, item=item_owners[item_id],
                                    approved_renderings=[row for row in renderings_by_item[item_id] if row["status"] == "approved"],
                                    precedents=precedents_by_item[item_id], source_metadata=research_source_metadata,
                                    expected_author=author, orthographic_source_ids=orthographic_source_ids,
                                    label=f"{label}.n2_correspondence",
                                )
                                errors.extend(application_errors)
                                if not application_errors:
                                    pinyin_source_routes[item_id] = n2
                                    inherited_interface_ids.add(item_id)
                            except (PipelineError, OSError, ValueError, TypeError) as exc:
                                errors.append(f"{label}.n2_correspondence inherited source application: {exc}")
                        else:
                            pinyin_source_routes[item_id] = n2
                    depth = item_owners[item_id].get("depth")
                    if disposition == "not-applicable-low-risk-local" and depth != "D":
                        warnings.append(
                            f"{label}: not-applicable N2 route on depth {depth or 'unset'} needs literary review"
                        )
                    if disposition in {
                        "attested-professional-correspondence",
                        "analytical-equivalent",
                        "proper-name-pinyin-route",
                    } and not qualified_source_ids and not orthographic_source_ids:
                        warnings.append(
                            f"{label}: selected N2 route has no linked qualified professional source"
                        )
                    verified_domains = {
                        row["domain"]
                        for row in precedents_by_item[item_id]
                        if row["status"] == "verified"
                        and row["source_id"] in qualified_source_ids
                    }
                    if depth == "A" and (
                        len(qualified_source_ids) < 2
                        or len(verified_domains) < 2
                    ):
                        warnings.append(
                            f"{label}: depth A has fewer than the recommended independent professional source lineages"
                        )

            expected_candidate_ids = {
                row["rendering_id"] for row in renderings_by_item[item_id]
            }
            approved = [
                row
                for row in renderings_by_item[item_id]
                if row["status"] == "approved"
            ]
            selected_id = approved[0]["rendering_id"] if len(approved) == 1 else None
            n3 = record.get("n3_rendering_design")
            selected_in_record = record.get("selected_rendering_id")
            if n3 is not None:
                if not isinstance(n3, dict):
                    errors.append(f"{label}.n3_rendering_design must be an object")
                else:
                    if selected_in_record is None:
                        selected_in_record = n3.get("selected_rendering_id")
                    if "candidate_ids" in n3:
                        candidate_ids = n3.get("candidate_ids")
                        if (
                            not isinstance(candidate_ids, list)
                            or any(
                                not isinstance(candidate_id, str)
                                for candidate_id in candidate_ids
                            )
                            or set(candidate_ids) != expected_candidate_ids
                            or len(candidate_ids) != len(set(candidate_ids))
                        ):
                            errors.append(
                                f"{label}.n3_rendering_design must cover the linked candidate set exactly"
                            )
            if selected_in_record != selected_id:
                errors.append(
                    f"{label} selected rendering does not match TSV approval"
                )
            if (
                item_owners[item_id].get("depth") == "B"
                and len(expected_candidate_ids) < 2
            ):
                warnings.append(
                    f"{label}: depth B has fewer than the recommended two rendering routes"
                )

            n4 = record.get("n4_system_review")
            if n4 is not None:
                if not isinstance(n4, dict):
                    errors.append(f"{label}.n4_system_review must be an object")
                else:
                    if "family_item_ids" in n4:
                        family_ids = n4.get("family_item_ids")
                        if (
                            not isinstance(family_ids, list)
                            or any(
                                not isinstance(family_id, str)
                                for family_id in family_ids
                            )
                            or len(family_ids) != len(set(family_ids))
                            or item_id not in family_ids
                            or any(
                                family_id not in item_owners
                                for family_id in family_ids
                            )
                        ):
                            errors.append(
                                f"{label}.n4_system_review has invalid family_item_ids"
                            )
                    approved_form = (
                        approved[0]["english_form"] if len(approved) == 1 else None
                    )
                    if "promotion_representation" in n4:
                        declaration = n4["promotion_representation"]
                        expected_author = producer_receipt.get("task_id", "")
                        if isinstance(declaration, dict) and declaration.get("producer_task_id") != expected_author:
                            try:
                                expected_author = inherited_author(record,
                                    ("n4_system_review", "promotion_representation"), declaration.get("producer_task_id"))
                                inherited_interface_ids.add(item_id)
                            except (PipelineError, OSError, ValueError, TypeError) as exc:
                                errors.append(f"{label}.n4_system_review.promotion_representation inherited author: {exc}")
                        declaration_errors = _validate_m3_promotion_representation(
                            declaration,
                            item=item_owners[item_id],
                            approved_renderings=approved,
                            termbase_tables=termbase_tables,
                            producer_task_id=expected_author,
                            label=f"{label}.n4_system_review.promotion_representation",
                            nomenclature_tables=tables,
                            item_record=record,
                            producer_attachments=producer.get("attachments", []),
                        )
                        errors.extend(declaration_errors)
                        if not declaration_errors:
                            promotion_representations[item_id] = declaration
                    for field_name, expected_value in {
                        "canonical_owner_id": item_owners[item_id].get(
                            "canonical_owner_id"
                        ),
                        "canonical_rendering": approved_form,
                    }.items():
                        if (
                            field_name in n4
                            and n4.get(field_name) != expected_value
                        ):
                            errors.append(
                                f"{label}.n4_system_review.{field_name} does not match final ledgers"
                            )

    review, artifact_errors = _read_m1_json_artifact(
        review_receipt["output_path"], label="M3 N2-N4 counter-review"
    )
    errors.extend(artifact_errors)
    if review is not None:
        errors.extend(
            _required_object_keys(
                review,
                M3_N2N4_REVIEW_REQUIRED_KEYS,
                label="M3 N2-N4 counter-review",
            )
        )
        for field_name, expected_value in {
            "schema_version": 1,
            "dossier_type": "m3-n2-n4-naming-counter-review",
            "stage": "M3",
            "batch_id": batch["batch_id"],
            "producer_receipt_id": producer_receipt_id,
            "producer_output_sha256": producer_receipt["output_sha256"],
            "subject_sha256": subject_sha256,
        }.items():
            if review.get(field_name) != expected_value:
                errors.append(f"M3 review {field_name} must be {expected_value!r}")
        indexed_records = _records_by_declared_item_set(
            review.get("item_reviews"),
            item_ids,
            label="M3 review item_reviews",
            errors=errors,
        )
        review_records = indexed_records
        for item_id in sorted(set(item_ids)):
            indexed = indexed_records.get(item_id)
            if indexed is None:
                continue
            index, record = indexed
            label = f"M3 review item_reviews[{index}]"
            errors.extend(
                _required_object_keys(
                    record, M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS, label=label
                )
            )
            if record.get("item_subject_sha256") != item_subjects[item_id]:
                errors.append(
                    f"{label}.item_subject_sha256 does not match the governed item"
                )
            if record.get("recommendation") not in {
                "accepted",
                "rework-required",
                "unresolved",
            }:
                errors.append(
                    f"{label}.recommendation must record an independent review disposition"
                )

    adjudication, artifact_errors = _read_m1_json_artifact(
        adjudication_receipt["output_path"], label="M3 N2-N4 adjudication"
    )
    errors.extend(artifact_errors)
    if adjudication is not None:
        errors.extend(
            _required_object_keys(
                adjudication,
                M3_N2N4_ADJUDICATION_REQUIRED_KEYS,
                label="M3 N2-N4 adjudication",
            )
        )
        for field_name, expected_value in {
            "schema_version": 1,
            "dossier_type": "m3-n2-n4-naming-adjudication",
            "stage": "M3",
            "batch_id": batch["batch_id"],
            "producer_receipt_id": producer_receipt_id,
            "review_receipt_id": review_receipt_id,
            "review_output_sha256": review_receipt["output_sha256"],
            "subject_sha256": subject_sha256,
            "disposition": "accepted",
        }.items():
            if adjudication.get(field_name) != expected_value:
                errors.append(f"M3 adjudication {field_name} must be {expected_value!r}")
        indexed_records = _records_by_declared_item_set(
            adjudication.get("item_adjudications"),
            item_ids,
            label="M3 adjudication item_adjudications",
            errors=errors,
        )
        adjudication_records = indexed_records
        for item_id in sorted(set(item_ids)):
            indexed = indexed_records.get(item_id)
            if indexed is None:
                continue
            index, record = indexed
            label = f"M3 adjudication item_adjudications[{index}]"
            errors.extend(
                _required_object_keys(
                    record,
                    M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS,
                    label=label,
                )
            )
            approved = [
                row
                for row in renderings_by_item[item_id]
                if row["status"] == "approved"
            ]
            selected_id = approved[0]["rendering_id"] if len(approved) == 1 else None
            for field_name, expected_value in {
                "item_subject_sha256": item_subjects[item_id],
                "disposition": "accepted",
                "selected_rendering_id": selected_id,
            }.items():
                if record.get(field_name) != expected_value:
                    errors.append(
                        f"{label}.{field_name} does not match the final ledgers"
                    )
            if (
                "canonical_owner_id" in record
                and record.get("canonical_owner_id")
                != item_owners[item_id].get("canonical_owner_id")
            ):
                errors.append(
                    f"{label}.canonical_owner_id does not match the final ledgers"
                )
    for item_id in inherited_interface_ids:
        c_index, c_record = review_records.get(item_id, (-1, {}))
        _, a_record = adjudication_records.get(item_id, (-1, {}))
        for role, value in (("review", c_record), ("adjudication", a_record)):
            if (value.get("item_subject_sha256") != item_subjects[item_id]
                    or not isinstance(value.get("reason"), str) or not value["reason"].strip()):
                errors.append(f"M3 inherited interface {item_id} lacks explicit current {role} disposition/reason")
        if (a_record.get("disposition") != "accepted"
                or a_record.get("selected_rendering_id") not in {row["rendering_id"] for row in renderings_by_item[item_id] if row["status"] == "approved"}):
            errors.append(f"M3 inherited interface {item_id} is not explicitly adopted by the current A")
        producer_indices = [index for index, row in enumerate(producer.get("item_records", [])) if row.get("item_id") == item_id] if producer else []
        if len(producer_indices) == 1:
            fragment = f"/item_records/{producer_indices[0]}"
            for value in (c_record, a_record):
                if "current_P_pointer" in value and value["current_P_pointer"] not in {fragment, dossier_path + "#" + fragment}:
                    errors.append(f"M3 inherited interface {item_id} current P pointer has drifted")
        c_fragment = f"/item_reviews/{c_index}"
        if "current_C_pointer" in a_record and a_record["current_C_pointer"] not in {c_fragment, review_receipt["output_path"] + "#" + c_fragment}:
            errors.append(f"M3 inherited interface {item_id} current C pointer has drifted")
    if promotion_representations or pinyin_source_routes:
        # This optional return must carry an accepted exact chain, even when
        # this validator is called directly rather than by validate_nomenclature.
        try:
            registry_rows = _read_exact_tsv_rows(
                receipt_path or TASK_RECEIPTS_PATH, TASK_RECEIPT_HEADER,
                label="M3 promotion representation receipt registry", require_rows=True,
            )
            for receipt_id, receipt in zip(
                (producer_receipt_id, review_receipt_id, adjudication_receipt_id),
                (producer_receipt, review_receipt, adjudication_receipt), strict=True,
            ):
                registered = [row for row in registry_rows if row["receipt_id"] == receipt_id]
                if len(registered) != 1 or any(
                    registered[0][key] != receipt.get(key) for key in TASK_RECEIPT_HEADER
                ):
                    errors.append("M3 promotion representation receipt differs from the actual registry")
        except (PipelineError, OSError) as exc:
            errors.append(f"M3 promotion representation receipt registry: {exc}")
        current_subject = m3_n2n4_batch_subject_sha256(
            item_ids, item_owners=item_owners, tables=tables,
            research_source_metadata=research_source_metadata,
            termbase_tables=termbase_tables,
        )
        if subject_sha256 != current_subject:
            errors.append("M3 promotion representation subject does not match the current package")
        errors.extend(validate_receipt_chain(
            receipts, producer_receipt_id=producer_receipt_id,
            review_receipt_id=review_receipt_id,
            adjudication_receipt_id=adjudication_receipt_id,
            stage="M3", scope_id=batch["batch_id"], dossier_path=dossier_path,
            subject_sha256=current_subject,
        ))
        for receipt in (producer_receipt, review_receipt, adjudication_receipt):
            try:
                _m2_locked_reference({
                    "path": receipt["output_path"], "sha256": receipt["output_sha256"],
                })
            except (PipelineError, OSError) as exc:
                errors.append(f"M3 promotion representation chain output: {exc}")
        for child, parent in (
            (review_receipt, producer_receipt), (adjudication_receipt, review_receipt),
        ):
            if child.get("input_sha256") != parent["output_sha256"]:
                errors.append("M3 promotion representation chain input hash has drifted")
    return {
        "errors": errors, "warnings": warnings,
        "promotion_representations": promotion_representations if not errors else {},
        "pinyin_source_routes": pinyin_source_routes if not errors else {},
    }


def _canonical_m2_snapshot_is_reopened(
    *,
    nomenclature_dir: Path,
    snapshot_path: Path,
    snapshot_status: Any,
) -> bool:
    """Identify preserved historical English rows after the formal M2 reopens."""
    return bool(
        nomenclature_dir.resolve()
        == (ROOT / "data" / "nomenclature").resolve()
        and snapshot_path.resolve()
        == (
            ROOT
            / "data"
            / "editorial"
            / "m2-chinese-nomenclature-snapshot.json"
        ).resolve()
        and snapshot_status == "stale"
    )


# Version 2 is opt-in. Frozen input witnesses are stage evidence, never a queue.
M2_EXTERNAL_PROFILE = "zh-external-screening-v2"
M2_EXTERNAL_INPUT_LOCKS = (
    {"path": "data/nomenclature/history/m2-external-input-items-72ACEAC00A61C131B08EDC2E6A11D80F6FB79BF9706DC5CEB0732B663CC3DB7F.tsv", "sha256": "72ACEAC00A61C131B08EDC2E6A11D80F6FB79BF9706DC5CEB0732B663CC3DB7F"},
    {"path": "build/staging/m2-repair-20260828-candidate/nomenclature/items.tsv", "sha256": "A47C164CD62E64C4E46A5F843E80A66B28F9D628A7A68D76B303B8EA21DB7048"},
    {"path": "build/translation-preparation/tp4-v2/materials-v2.json", "sha256": "63F8DE753FA0C0A5712690B37E68D6F939BDC94499AC5735198A8FC1319C5805"},
    {"path": "docs/research/translation-preparation/tp4-materials-v2.md", "sha256": "2D6E648355D54C5C0E4A5FCBD32E350E6BFD27077868D9CB48089AED1CCF71E6"},
    {"path": "docs/research/translation-preparation/tp4-outcome-v2-20261003.md", "sha256": "1F8D6FADB5EA9486B32C602D08FBD4151C560FEC289FC50726FABE4ACFBDD7D0"},
)
M2_EXTERNAL_TP_COUNT = 427
M2_EXTERNAL_TP_CRITICAL = "AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46"


M2_EXTERNAL_ENGLISH_HISTORY_HASHES = {'english-precedents': 'B66591E90649C03F2C84DC4CFB71D2BE6BE654D16989A7A172FD982DD846B424', 'rendering-candidates': '8985BB0B40B2CA38FA0DED49E22AF106DE4513D964E7B9EA0F11B55CABB0FF00', 'name-analysis-english': '736877F7F46DF1C918B01C559BAE29DBC9E4D7CAE79544C3F0E7D5ED57096E32'}


def _m2_external_english_permission(snapshot_path: Path, receipt_path: Path | None) -> bool:
    try:
        if snapshot_path.resolve() != M2_NOMENCLATURE_SNAPSHOT_PATH.resolve():
            return False
        doc = load_json(snapshot_path)
        if doc.get("schema_version") != 2 or doc.get("acceptance_profile") != M2_EXTERNAL_PROFILE or doc.get("status") != "captured":
            return False
        receipts = validate_task_receipts(receipt_path)
        chain = validate_codex_artifact_receipts(doc, receipts, stage="M2", scope_id="PROJECT",
            producer_required=True, review_required=True, acceptance_required=True,
            subject_sha256=governed_subject_sha256(doc))
        gate = load_json(GATE_PATH)
        decisions = validate_editorial_decisions(gate)
        locks = validate_gate_artifact_locks(gate, decisions)
        return bool(receipts["valid"] and not chain["errors"] and chain["receipt_chain_accepted"]
            and all(decisions.get(key) and locks["verified"].get(key) for key in
                ("local_source_structure_policy_accepted", "target_language_confirmed", "intended_use_confirmed",
                 "full_text_alignment_completed", "chinese_nomenclature_research_completed")))
    except (PipelineError, OSError, KeyError, ValueError, TypeError):
        return False


def _m2_external_route(manifest: dict[str, Any]) -> bool:
    return manifest.get("schema_version") == 2 and manifest.get("acceptance_profile") == M2_EXTERNAL_PROFILE


def _m2_locked_reference(ref: Any) -> Path:
    if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
        raise PipelineError("M2 locked reference keys mismatch")
    if not isinstance(ref["path"], str) or not ref["path"] or Path(ref["path"]).is_absolute():
        raise PipelineError("M2 evidence path must be workspace relative")
    path = (ROOT / ref["path"]).resolve()
    try:
        path.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise PipelineError("M2 evidence escapes the workspace") from exc
    if not isinstance(ref["sha256"], str) or not re.fullmatch(r"[A-F0-9]{64}", ref["sha256"]):
        raise PipelineError("M2 evidence has invalid SHA-256")
    if not path.is_file() or sha256_bytes(path.read_bytes()) != ref["sha256"]:
        raise PipelineError(f"M2 evidence missing or drifted: {ref['path']}")
    return path


def m2_external_tp_anchor(entry: dict[str, Any]) -> str:
    """Read a declared TP use anchor, never infer a literary first attestation.

    The frozen late TP entries use two older packaging shapes: an ordered
    explicit anchor list, or canonical paragraph IDs in their readable body.
    These are the same locked evidence, not permission to search the novel or
    silently repair a malformed declared anchor.
    """
    pattern = r"SU-[0-9]{6}-P[0-9]{4}"
    anchor = entry.get("first_anchor")
    if "first_anchor" not in entry:
        if "explicit_su_anchors" in entry:
            declared = entry["explicit_su_anchors"]
            if not isinstance(declared, list) or not declared:
                raise PipelineError("M2 TP declared anchor list is malformed or empty")
            anchor = declared[0]
        else:
            body = entry.get("body")
            found = re.search(r"(?<![A-Za-z0-9_-])" + pattern + r"(?![A-Za-z0-9_-])", body) if isinstance(body, str) else None
            anchor = found.group() if found else None
    if not isinstance(anchor, str) or not re.fullmatch(pattern, anchor):
        raise PipelineError("M2 TP input has no valid declared local paragraph anchor")
    return anchor


def m2_external_input_census(item_owners: dict[str, dict[str, str]]) -> dict[str, dict[str, Any]]:
    """Derive the exact universe from fixed witnesses plus actual formal additions."""
    paths = [_m2_locked_reference(ref) for ref in M2_EXTERNAL_INPUT_LOCKS]
    inputs: dict[str, dict[str, Any]] = {}
    inherited_ids: set[str] = set()
    for label, path in zip(("formal", "repair"), paths[:2], strict=True):
        rows = _read_exact_tsv_rows(path, NOMENCLATURE_TABLE_SCHEMAS["items"], label=f"M2 {label} input", require_rows=True)
        seen: set[str] = set()
        for row in rows:
            item_id = row["item_id"]
            if not re.fullmatch(r"NOM-[0-9]{6}", item_id) or item_id in seen:
                raise PipelineError(f"M2 frozen {label} input has unknown/duplicate identity")
            seen.add(item_id)
            inherited_ids.add(item_id)
            entry = inputs.setdefault(f"item:{item_id}", {"item_id": item_id, "variants": []})
            entry["variants"].append({"source": label, "record_sha256": canonical_payload_sha256(row),
                                      "anchor": row["context_anchor"], "historical_status": row["research_status"]})
    tp = load_json(paths[2])
    entries = tp.get("entries")
    if not isinstance(entries, list) or len(entries) != M2_EXTERNAL_TP_COUNT:
        raise PipelineError("M2 TP input census differs from the locked completed preparation")
    for entry in entries:
        key = entry.get("id", "")
        if not re.fullmatch(r"TP-[0-9]{3}", key) or key in inputs or not entry.get("body"):
            raise PipelineError("M2 TP input has unknown/duplicate identity or absent text")
        inputs[key] = {"record_sha256": canonical_payload_sha256(entry), "anchor": m2_external_tp_anchor(entry), "tp": True}
    for item_id, row in item_owners.items():
        if item_id not in inherited_ids:
            inputs[f"item:{item_id}"] = {"item_id": item_id, "variants": [{"source": "actual-addition", "record_sha256": nomenclature_item_subject_sha256(item_id, "M2", item_owners=item_owners, tables={"forms": [], "chinese-origins": [], "name-analysis": []}), "anchor": row["context_anchor"]}]}
    return inputs


def _m2_external_name_witness(
    *,
    snapshot_path: Path,
    receipts: dict[str, Any],
) -> list[dict[str, str]]:
    """Read the exact NAME witness signed by the current accepted M2 P."""
    snapshot = load_json(snapshot_path)
    if (snapshot.get("schema_version") != 2
            or snapshot.get("acceptance_profile") != M2_EXTERNAL_PROFILE
            or snapshot.get("status") != "captured"):
        raise PipelineError("M2 NAME witness requires a captured v2 snapshot")
    if snapshot_path.resolve() != M2_NOMENCLATURE_SNAPSHOT_PATH.resolve():
        raise PipelineError("M2 NAME view requires the formal accepted snapshot path")
    subject = governed_subject_sha256(snapshot)
    chain = validate_codex_artifact_receipts(
        snapshot, receipts, stage="M2", scope_id="PROJECT",
        producer_required=True, review_required=True, acceptance_required=True,
        subject_sha256=subject,
    )
    if not receipts.get("valid") or chain["errors"] or not chain["receipt_chain_accepted"]:
        raise PipelineError("M2 NAME view requires the current accepted PROJECT P/C/A")
    producer_row = receipts["by_id"][snapshot["producer_receipt_id"]]
    producer = load_json(_m2_locked_reference({
        "path": producer_row["output_path"], "sha256": producer_row["output_sha256"],
    }))
    if (not isinstance(producer, dict)
            or producer.get("task_id") != producer_row["task_id"]
            or producer.get("subject_sha256") != subject
            or producer.get("chinese_projection_sha256") != snapshot["chinese_projection_sha256"]):
        raise PipelineError("M2 NAME witness is not bound to the accepted Chinese projection")
    input_ref = producer.get("input_manifest")
    if (not isinstance(input_ref, dict)
            or input_ref.get("sha256") != producer_row["input_sha256"]):
        raise PipelineError("M2 NAME witness input manifest lacks the accepted P receipt binding")
    input_manifest = load_json(_m2_locked_reference({
        key: input_ref.get(key) for key in ("path", "sha256")
    }))
    ref = producer.get("candidate_output_locks", {})
    if not isinstance(ref, dict):
        raise PipelineError("M2 NAME witness output locks reference must be an object")
    locks = load_json(_m2_locked_reference({key: ref.get(key) for key in ("path", "sha256")}))
    root_ref = producer.get("candidate_root")
    candidate_root = root_ref.get("path") if isinstance(root_ref, dict) else root_ref
    if (not isinstance(candidate_root, str) or not candidate_root
            or Path(candidate_root).is_absolute()):
        raise PipelineError("M2 NAME witness candidate root must be workspace relative")
    try:
        (ROOT / candidate_root).resolve().relative_to(ROOT.resolve())
    except ValueError as exc:
        raise PipelineError("M2 NAME witness candidate root escapes the workspace") from exc
    if (not isinstance(locks, dict) or not isinstance(locks.get("files"), list)
            or any(not isinstance(entry, dict) for entry in locks["files"])):
        raise PipelineError("M2 NAME witness output locks require a files list")
    name_path = f"{candidate_root}/nomenclature/name-analysis.tsv"
    if isinstance(root_ref, dict):
        # The original format binds the literary P in the output lock itself.
        if (locks.get("candidate_root") != candidate_root
                or locks.get("subject_sha256") != subject
                or locks.get("task_id") != producer_row["task_id"]):
            raise PipelineError("M2 NAME witness output locks lack the accepted P binding")
        entry_path = "nomenclature/name-analysis.tsv"
    else:
        # A mechanical files lock is not a literary signature. The accepted P
        # signs it AND the canonical manifest, whose bytes are the P's receipt
        # input. Never infer authorship from the manifest's preparation fields.
        if (not isinstance(input_manifest, dict)
                or input_manifest.get("stage") != "M2"
                or input_manifest.get("scope_id") != "PROJECT"
                or input_manifest.get("subject_sha256") != subject
                or input_manifest.get("chinese_projection_sha256") != snapshot["chinese_projection_sha256"]
                or input_manifest.get("screening_sha256") != snapshot.get("screening_sha256")
                or producer.get("screening_sha256") != snapshot.get("screening_sha256")):
            raise PipelineError("M2 NAME witness canonical input manifest binding mismatch")
        candidates = input_manifest.get("candidate_files")
        if (not isinstance(candidates, list)
                or any(not isinstance(entry, dict) for entry in candidates)):
            raise PipelineError("M2 NAME witness canonical input manifest requires candidate_files")
        entry_path = name_path
        manifest_names = [entry for entry in candidates if entry.get("path") == name_path]
        if len(manifest_names) != 1:
            raise PipelineError("M2 NAME witness is missing or duplicate in the canonical input manifest")
    entries = [entry for entry in locks["files"] if entry.get("path") == entry_path]
    if len(entries) != 1:
        raise PipelineError("M2 NAME witness is missing or duplicate in the original output locks")
    if (isinstance(root_ref, str)
            and entries[0].get("sha256") != manifest_names[0].get("sha256")):
        raise PipelineError("M2 NAME witness differs between canonical input manifest and output locks")
    historical_path = _m2_locked_reference({
        "path": name_path,
        "sha256": entries[0].get("sha256"),
    })
    historical = _read_exact_tsv_rows(
        historical_path, NOMENCLATURE_TABLE_SCHEMAS["name-analysis"],
        label="accepted M2 NAME witness",
    )
    return historical


def _m2_external_accepted_name_view(
    current: list[dict[str, str]],
    *,
    snapshot_path: Path,
    receipts: dict[str, Any],
) -> list[dict[str, str]]:
    """Restore only signed M2 English placeholders; reject all Chinese drift."""
    if not snapshot_path.exists():
        return current
    snapshot = load_json(snapshot_path)
    if (snapshot.get("schema_version") != 2
            or snapshot.get("acceptance_profile") != M2_EXTERNAL_PROFILE
            or snapshot.get("status") != "captured"):
        return current
    historical = _m2_external_name_witness(
        snapshot_path=snapshot_path, receipts=receipts,
    )
    by_id = {row["name_analysis_id"]: row for row in historical}
    current_ids = [row["name_analysis_id"] for row in current]
    if (len(by_id) != len(historical) or len(set(current_ids)) != len(current_ids)
            or set(current_ids) != set(by_id)):
        raise PipelineError("M2 NAME view membership has drifted")
    english_fields = {"pinyin_form", "recommended_strategy", "status"}
    chinese_fields = set(NOMENCLATURE_TABLE_SCHEMAS["name-analysis"]) - english_fields - {"review_receipt_id"}
    view = []
    for row in current:
        old = by_id[row["name_analysis_id"]]
        for field in sorted(chinese_fields):
            if row[field] != old[field]:
                raise PipelineError(f"{row['name_analysis_id']}: accepted M2 NAME {field} has drifted")
        # Promotion to approved is M3-owned. Supersession, revival and demotion
        # change Chinese membership and cannot borrow a historical status.
        if (row["status"] != old["status"]
                and not (old["status"] in {"proposed", "reviewed"} and row["status"] == "approved")):
            raise PipelineError(f"{row['name_analysis_id']}: accepted M2 NAME status/membership has drifted")
        view.append({**row, **{field: old[field] for field in english_fields}})
    return view


M2_NAME_ENGLISH_FIELDS = ("pinyin_form", "recommended_strategy", "status")


def _m2_successor_name_splice(
    current: list[dict[str, str]], witness: list[dict[str, str]],
    candidate: list[dict[str, str]],
) -> list[dict[str, str]]:
    """Install signed Chinese fields without erasing later M3-owned values."""
    ids = lambda rows: [row["name_analysis_id"] for row in rows]
    current_ids = ids(current)
    if (len(set(current_ids)) != len(current_ids)
            or ids(candidate) != current_ids or ids(witness) != current_ids):
        raise PipelineError("M2 successor NAME membership/order must remain unchanged")
    result = []
    for now, old, new in zip(current, witness, candidate, strict=True):
        if any(new[field] != old[field] for field in M2_NAME_ENGLISH_FIELDS):
            raise PipelineError("M2 successor cannot introduce English NAME values or membership changes")
        result.append({**new, **{field: now[field] for field in M2_NAME_ENGLISH_FIELDS}})
    return result


def _m2_successor_candidate_english(
    candidate_nom: Path, tables: dict[str, list[dict[str, str]]],
    snapshot_path: Path,
) -> None:
    """Read-only candidate permission: preserve accepted English, never create it."""
    if (candidate_nom.resolve() == NOMENCLATURE_DIR.resolve()
            or not _m2_external_english_permission(snapshot_path, TASK_RECEIPTS_PATH)):
        raise PipelineError("M2 successor candidate requires the actual accepted formal predecessor")
    for name in ("english-precedents", "rendering-candidates"):
        if (candidate_nom / f"{name}.tsv").read_bytes() != (NOMENCLATURE_DIR / f"{name}.tsv").read_bytes():
            raise PipelineError("M2 successor candidate cannot introduce English research or renderings")
    current = _read_exact_tsv_rows(
        NOMENCLATURE_DIR / "name-analysis.tsv", NOMENCLATURE_TABLE_SCHEMAS["name-analysis"],
        label="current NAME",
    )
    witness = _m2_external_name_witness(
        snapshot_path=snapshot_path, receipts=validate_task_receipts(),
    )
    _m2_successor_name_splice(current, witness, tables["name-analysis"])
    current_items = _read_exact_tsv_rows(
        NOMENCLATURE_DIR / "items.tsv", NOMENCLATURE_TABLE_SCHEMAS["items"], label="current items")
    if ([row["item_id"] for row in current_items] != [row["item_id"] for row in tables["items"]]
            or any(before[field] != after[field]
                   for before, after in zip(current_items, tables["items"], strict=True)
                   for field in ("canonical_owner_id", "research_status"))):
        raise PipelineError("M2 successor cannot change current item membership or M3-owned item fields")
    old_dossiers = _read_exact_tsv_rows(
        NOMENCLATURE_DIR / "dossiers.tsv", NOMENCLATURE_TABLE_SCHEMAS["dossiers"], label="current dossiers")
    if ([row for row in old_dossiers if row["stage"] == "M3"]
            != [{key: row[key] for key in NOMENCLATURE_TABLE_SCHEMAS["dossiers"]}
                for row in tables["dossiers"] if row["stage"] == "M3"]):
        raise PipelineError("M2 successor cannot change the current M3 package declarations")
    if load_json(candidate_nom / "manifest.json").get("english_naming_complete") != load_json(NOMENCLATURE_MANIFEST_PATH).get("english_naming_complete"):
        raise PipelineError("M2 successor cannot relabel the English manifest")


def _m2_external_inherited_member_projection(
    group: dict[str, Any],
    member: dict[str, Any],
    *,
    tables: dict[str, list[dict[str, str]]],
    source_metadata: dict[str, dict[str, str]],
) -> dict[str, Any]:
    claims = {
        row["claim_id"]: {key: row[key] for key in NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"]}
        for row in tables["chinese-origins"]
    }
    names = {
        row["name_analysis_id"]: {key: row[key] for key in NOMENCLATURE_TABLE_SCHEMAS["name-analysis"]}
        for row in tables["name-analysis"]
    }
    selected_claims = [claims[key] for key in sorted(member["claim_ids"])] + member["external_claims"]
    source_ids = sorted({row["source_id"] for row in selected_claims})
    selected_sources = [
        {key: source_metadata[source_id][key] for key in RESEARCH_SOURCE_HEADER}
        for source_id in source_ids
    ]
    return {
        "item_id": member["item_id"],
        "input_ids": sorted(member["input_ids"]),
        "claim_ids": sorted(member["claim_ids"]),
        "claims": selected_claims,
        "source_ids": source_ids,
        "sources": selected_sources,
        "name_analysis_ids": sorted(member["name_analysis_ids"]),
        "name_analysis": [{field: value for field, value in names[key].items()
                           if field != "review_receipt_id"}
                          for key in sorted(member["name_analysis_ids"])],
        "local_anchors": sorted(member["local_anchors"], key=lambda row: (row["anchor"], row["sha256"])),
        "adjudication_excerpt": member["adjudication_excerpt"],
        "reviewed_scope": member["reviewed_scope"],
        "in_book_interpretation": group.get("in_book_interpretation", ""),
        "limits": group.get("limits", ""),
        "later_translation_guidance": group.get("later_translation_guidance", ""),
    }


def _m2_runtime_invocation_paths_match(
    declared_job: str, declared_result: str, project_job: str,
) -> bool:
    """Compare locked CLI job/result relationships without accessing old roots.

    Absolute Windows/POSIX paths must share a root prefix and the complete
    project-relative suffix. Relative paths must be complete project paths;
    a bare result.md has no declared base and is not guessed. Host prefixes
    are historical context, not task identity or evidence-read destinations.
    """
    job_parts = PurePosixPath(project_job).parts

    def prefix(value: str, expected: tuple[str, ...]):
        if not value or "\0" in value:
            return None
        windows = PureWindowsPath(value)
        path = windows if windows.drive or "\\" in value else PurePosixPath(value)
        parts = path.parts
        # Historical Windows invocations retain Windows lexical case semantics
        # even when the copied evidence is read on a POSIX host.
        comparable = tuple(part.casefold() for part in parts) if isinstance(path, PureWindowsPath) else parts
        expected_parts = tuple(part.casefold() for part in expected) if isinstance(path, PureWindowsPath) else expected
        if ".." in parts or comparable[-len(expected):] != expected_parts:
            return None
        if path.is_absolute():
            return (type(path), type(path)(*parts[:-len(expected)]))
        if path.anchor or comparable != expected_parts:
            return None  # Includes drive-relative and root-relative Windows paths.
        return ("project-relative",)

    job_prefix = prefix(declared_job, job_parts)
    result_prefix = prefix(declared_result, (*job_parts, "result.md"))
    return job_prefix is not None and job_prefix == result_prefix


def _validate_m2_inherited_adjudicator_runtime(
    adjudication: dict[str, Any], evidence_refs: set[tuple[str, str]],
) -> None:
    """Bind a CLI A to its existing host record and already delivered bytes.

    This is optional evidence in the current group, not a receipt or a new
    signature by the old task. PROJECT still reviews its actual provenance.
    """
    runtime = adjudication["runtime_evidence"]
    if not isinstance(runtime, dict) or set(runtime) != {"request", "stdout", "result", "artifact"}:
        raise PipelineError("runtime evidence keys mismatch")
    paths = {}
    for key, ref in runtime.items():
        paths[key] = _m2_locked_reference(ref)
        if (ref["path"], ref["sha256"]) not in evidence_refs:
            raise PipelineError("runtime evidence is absent from dispositions.evidence")
    job = paths["request"].parent
    if not re.fullmatch(r"build/cli-construction/[^/]+/job-[0-9]+", job.relative_to(ROOT.resolve()).as_posix()):
        raise PipelineError("runtime evidence is not an original CLI job")
    if (any(path.parent != job for path in paths.values())
            or any(paths[key].name != name for key, name in
                   (("request", "request.json"), ("stdout", "stdout.jsonl"), ("result", "result.md")))):
        raise PipelineError("runtime evidence must belong to the same original job")
    archived = _m2_locked_reference(adjudication["artifact"])
    if (archived.relative_to(ROOT.resolve()).parts[0] not in {"data", "docs"}
            or paths["artifact"].read_bytes() != archived.read_bytes()):
        raise PipelineError("runtime output differs from its archived adjudication")
    request = json.loads(paths["request"].read_text(encoding="utf-8"))
    events = [json.loads(line) for line in paths["stdout"].read_text(encoding="utf-8").splitlines()]
    if (not isinstance(request, dict) or request.get("status") != "completed"
            or type(request.get("exit_code")) is not int or request["exit_code"] != 0):
        raise PipelineError("runtime request is not completed with exit 0")
    task = adjudication["task_id"]
    if (not isinstance(task, str) or not re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", task)
            or request.get("task_id") != task or not events
            or any(not isinstance(event, dict) or not isinstance(event.get("item", {}), dict) for event in events)
            or events[0].get("type") != "thread.started" or events[0].get("thread_id") != task
            or sum(event.get("type") == "thread.started" for event in events) != 1
            or events[-1].get("type") != "turn.completed"):
        raise PipelineError("runtime task_id must match the same job's first thread.started and completed turn")
    args = request.get("args")
    if not isinstance(args, list) or any(not isinstance(arg, str) for arg in args):
        raise PipelineError("runtime request has no original invocation")
    for flag in ("--cd", "--output-last-message"):
        if args.count(flag) != 1 or args.index(flag) + 1 == len(args):
            raise PipelineError("runtime invocation does not identify its job/result")
    if not _m2_runtime_invocation_paths_match(
        args[args.index("--cd") + 1], args[args.index("--output-last-message") + 1],
        job.relative_to(ROOT.resolve()).as_posix(),
    ):
        raise PipelineError("runtime invocation job/result path differs")
    result_hash = request.get("result_sha256")
    if not isinstance(result_hash, str) or result_hash.upper() != runtime["result"]["sha256"]:
        raise PipelineError("runtime request does not lock its completed result")
    messages = [event["item"].get("text") for event in events
                if event.get("type") == "item.completed" and event.get("item", {}).get("type") == "agent_message"]
    result_text = paths["result"].read_text(encoding="utf-8").rstrip("\r\n")
    if (not messages or not isinstance(messages[-1], str) or messages[-1].rstrip("\r\n") != result_text
            or paths["artifact"].name not in result_text):
        raise PipelineError("runtime result does not match its delivered artifact message")
    # A file later copied into the old job cannot inherit its identity. Require
    # the existing completed stdout to attest this output digest, not input
    # command text, a future packaging lock, or an owner-supplied UUID.
    output_hash = adjudication["artifact"]["sha256"]
    hash_pattern = r"(?<![A-F0-9])" + output_hash + r"(?![A-F0-9])"
    for event in events:
        item = event.get("item", {})
        command, output = item.get("command"), item.get("aggregated_output")
        if (event.get("type") == "item.completed" and item.get("type") == "command_execution"
                and item.get("status") == "completed" and type(item.get("exit_code")) is int
                and item["exit_code"] == 0 and isinstance(command, str) and isinstance(output, str)
                and paths["artifact"].name in command and re.search(hash_pattern, output.upper())):
            return
    raise PipelineError("runtime stdout does not attest the exact completed artifact hash")


def _validate_m2_external_inherited_chain(
    group: dict[str, Any],
    *,
    item_owners: dict[str, dict[str, str]],
    tables: dict[str, list[dict[str, str]]],
    source_metadata: dict[str, dict[str, str]],
    evidence_refs: set[tuple[str, str]],
    group_anchors: dict[str, str],
    input_anchors: dict[str, str] | None = None,
    receipts: dict[str, Any] | None = None,
    actual_addition_ids: set[str] | None = None,
) -> tuple[dict[str, dict[str, Any]], list[str]]:
    errors: list[str] = []
    memberships: dict[str, dict[str, Any]] = {}
    gid = group.get("group_id", "unknown group")
    chain = group.get("inherited_chain")
    chain_keys = {"schema_version", "producer", "counter_review", "adjudication", "members"}
    if (not isinstance(chain, dict) or set(chain) - {"attachments"} != chain_keys
            or chain.get("schema_version") != 2):
        return memberships, [f"{gid}: inherited chain keys/version mismatch"]
    if group.get("mode") not in {"reuse", "new-research"}:
        errors.append(f"{gid}: inherited chain is only valid for adopted external claims")

    specs = (
        ("producer", {"task_id", "artifact"}),
        ("counter_review", {"task_id", "artifact", "locks_producer_sha256"}),
        ("adjudication", {"task_id", "artifact", "locks_counter_review_sha256", "disposition", "disposition_excerpt"}),
    )
    role_values: dict[str, dict[str, Any]] = {}
    role_text: dict[str, str] = {}
    role_hashes: dict[str, str] = {}
    role_paths: set[str] = set()
    task_ids: list[str] = []
    for role, keys in specs:
        value = chain.get(role)
        optional_keys = {"runtime_evidence"} if role == "adjudication" else set()
        if not isinstance(value, dict) or set(value) - optional_keys != keys:
            errors.append(f"{gid}: inherited {role} structure differs")
            continue
        task_id = value.get("task_id")
        ref = value.get("artifact")
        if not isinstance(task_id, str) or not is_canonical_codex_task_id(task_id):
            errors.append(f"{gid}: inherited {role} task_id is not canonical")
        else:
            task_ids.append(task_id)
        try:
            path = _m2_locked_reference(ref)
            if (ref["path"], ref["sha256"]) not in evidence_refs:
                errors.append(f"{gid}: inherited {role} output is absent from dispositions.evidence")
            if ref["path"] in role_paths:
                errors.append(f"{gid}: inherited P/C/A outputs must be distinct")
            role_paths.add(ref["path"])
            role_hashes[role] = ref["sha256"]
            role_text[role] = path.read_text(encoding="utf-8")
            role_values[role] = value
        except (PipelineError, OSError, UnicodeError, KeyError, TypeError) as exc:
            errors.append(f"{gid}: inherited {role} output is invalid: {exc}")

    if len(task_ids) != 3 or len(set(task_ids)) != 3:
        errors.append(f"{gid}: inherited P/C/A require three distinct task_id values")
    # Existing receipts retain their real lifecycle. Omitting a receipt ID in
    # the new projection cannot revive an originally rejected/stale chain.
    for role, value in role_values.items():
        ref = value["artifact"]
        for row in (receipts or {}).get("by_id", {}).values():
            if row.get("output_path") != ref["path"] and row.get("output_sha256") != ref["sha256"]:
                continue
            expected_role = "counter-reviewer" if role == "counter_review" else ("adjudicator" if role == "adjudication" else role)
            expected_status = "accepted" if role == "adjudication" else "completed"
            if (row.get("task_id") != value["task_id"] or row.get("output_sha256") != ref["sha256"]
                    or row.get("stage") != "M2" or row.get("role") != expected_role
                    or row.get("status") != expected_status):
                errors.append(f"{gid}: referenced inherited {role} receipt is failed, stale or mismatched")
            predecessor = {"counter_review": "producer", "adjudication": "counter_review"}.get(role)
            if predecessor and row.get("input_sha256") != role_hashes.get(predecessor):
                errors.append(f"{gid}: registered inherited receipt does not lock its actual predecessor")
    producer_hash = role_hashes.get("producer")
    review_hash = role_hashes.get("counter_review")
    producer_task = role_values.get("producer", {}).get("task_id", "")
    review_task = role_values.get("counter_review", {}).get("task_id", "")
    adjudicator_task = role_values.get("adjudication", {}).get("task_id", "")
    if (
        "counter_review" in role_values
        and role_values["counter_review"].get("locks_producer_sha256") != producer_hash
    ):
        errors.append(f"{gid}: counter-review does not lock the inherited producer output")
    if (
        "adjudication" in role_values
        and role_values["adjudication"].get("locks_counter_review_sha256") != review_hash
    ):
        errors.append(f"{gid}: adjudication does not lock the inherited counter-review output")
    adjudication = role_values.get("adjudication", {})
    if adjudication and adjudication.get("disposition") not in {"adopted", "adopted-with-limits"}:
        errors.append(f"{gid}: inherited adjudication has no adopting disposition")
    disposition_excerpt = adjudication.get("disposition_excerpt", "")
    if (
        not isinstance(disposition_excerpt, str)
        or not disposition_excerpt
        or disposition_excerpt not in role_text.get("adjudication", "")
    ):
        errors.append(f"{gid}: inherited A disposition is not explicit in its locked output")
    producer_text = role_text.get("producer", "")
    review_text = role_text.get("counter_review", "")
    adjudication_text = role_text.get("adjudication", "")
    if producer_hash and not re.search(r"(?<![A-F0-9])" + producer_hash + r"(?![A-F0-9])", review_text.upper()):
        errors.append(f"{gid}: counter-review output does not cite the producer output hash")
    if review_hash and not re.search(r"(?<![A-F0-9])" + review_hash + r"(?![A-F0-9])", adjudication_text.upper()):
        errors.append(f"{gid}: adjudication output does not cite the locked C output")
    if producer_task and producer_task not in review_text:
        errors.append(f"{gid}: counter-review does not identify the producer task")
    runtime_bound = False
    if "runtime_evidence" in adjudication:
        try:
            _validate_m2_inherited_adjudicator_runtime(adjudication, evidence_refs)
            runtime_bound = True
        except (PipelineError, OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
            errors.append(f"{gid}: inherited adjudication runtime evidence is invalid: {exc}")
    if (any(task and task not in adjudication_text for task in (producer_task, review_task))
            or (adjudicator_task and adjudicator_task not in adjudication_text and not runtime_bound)):
        errors.append(f"{gid}: adjudication does not identify all three task identities")

    # Old C may lock a member table rather than repeat it. These are original
    # attachments, never a future projection signed on behalf of an old task.
    locked_texts = {
        (value["artifact"]["path"], value["artifact"]["sha256"]): role_text[role]
        for role, value in role_values.items()
    }
    scope_refs = {
        (role_values[role]["artifact"]["path"], role_values[role]["artifact"]["sha256"])
        for role in ("producer", "counter_review") if role in role_values
    }
    attachments = chain.get("attachments", [])
    if not isinstance(attachments, list):
        return {}, errors + [f"{gid}: inherited attachments must be an array"]
    for attachment in attachments:
        try:
            if not isinstance(attachment, dict) or set(attachment) != {"artifact", "locked_by"}:
                raise PipelineError("attachment keys mismatch")
            ref, parent = attachment["artifact"], attachment["locked_by"]
            if not isinstance(parent, dict) or set(parent) != {"path", "sha256"}:
                raise PipelineError("attachment parent keys mismatch")
            parent_key = (parent["path"], parent["sha256"])
            path = _m2_locked_reference(ref)
            key = (ref["path"], ref["sha256"])
            if key in locked_texts or key not in evidence_refs or parent_key not in locked_texts:
                raise PipelineError("attachment is duplicate, undeclared or lacks a locked predecessor")
            if not re.search(r"(?<![A-F0-9])" + ref["sha256"] + r"(?![A-F0-9])", locked_texts[parent_key].upper()):
                raise PipelineError("attachment hash is absent from its original predecessor")
            locked_texts[key] = path.read_text(encoding="utf-8")
            if parent_key in scope_refs:
                scope_refs.add(key)
        except (PipelineError, OSError, UnicodeError, KeyError, TypeError) as exc:
            errors.append(f"{gid}: invalid inherited attachment: {exc}")

    if not isinstance(chain.get("members"), list) or not chain["members"]:
        errors.append(f"{gid}: inherited chain members must be a nonempty array")
        return memberships, errors
    claims_by_id = {row["claim_id"]: row for row in tables["chinese-origins"]}
    names_by_item: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
    for row in tables["name-analysis"]:
        names_by_item[row["item_id"]].append(row)
    group_claim_ids = set(group.get("required_claim_ids", []))
    member_ids: set[str] = set()
    member_claim_ids: set[str] = set()
    member_input_ids: set[str] = set()
    original_member_keys: set[tuple[str, str]] = set()
    for member in chain["members"]:
        member_keys = {
            "item_id", "claim_ids", "source_ids", "name_analysis_ids",
            "local_anchors", "adjudication_excerpt", "projection_sha256",
            "input_ids", "external_claims", "reviewed_scope",
        }
        if not isinstance(member, dict) or set(member) != member_keys:
            errors.append(f"{gid}: inherited member structure differs")
            continue
        item_id = member["item_id"]
        ids = member["input_ids"]
        if (not isinstance(ids, list) or not ids
                or any(not isinstance(key, str) or key not in group.get("input_ids", []) or key in member_input_ids for key in ids)
                or len(ids) != len(set(ids))):
            errors.append(f"{gid}: inherited input membership differs or is duplicated")
            continue
        if not isinstance(item_id, str) or (item_id and (item_id not in item_owners or item_id in member_ids)):
            errors.append(f"{gid}: inherited member item is unknown or duplicated")
            continue
        if item_id:
            member_ids.add(item_id)
        if ((item_id and any(key.startswith("item:") and key != f"item:{item_id}" for key in ids))
                or (not item_id and any(not re.fullmatch(r"TP-[0-9]{3}", key) for key in ids))):
            errors.append(f"{gid}: inherited member cannot redirect inventory inputs or invent TP IDs")
        item_claim_ids = sorted(
            key for key in group_claim_ids if claims_by_id.get(key, {}).get("item_id") == item_id
        )
        if member["claim_ids"] != item_claim_ids or (item_id and not item_claim_ids):
            errors.append(f"{gid}/{item_id}: inherited claim membership differs from required claims")
        item_name_ids = sorted(row["name_analysis_id"] for row in names_by_item[item_id]
                               if row["status"] in {"reviewed", "approved"})
        if member["name_analysis_ids"] != item_name_ids:
            errors.append(f"{gid}/{item_id}: inherited name-analysis membership differs")
        external_claims = member["external_claims"]
        tp_claim_keys = {"claim_type", "lineage", "claim_text", "source_id", "locator",
                         "evidence_excerpt_or_fact", "accessed_at", "notes"}
        if (not isinstance(external_claims, list) or (item_id and external_claims)
                or (not item_id and not external_claims)
                or any(not isinstance(row, dict) or set(row) != tp_claim_keys
                       or any(not isinstance(value, str) for value in row.values()) for row in external_claims)):
            errors.append(f"{gid}: inherited TP external claims have invalid structure")
            continue
        for claim in external_claims:
            source = source_metadata.get(claim["source_id"], {})
            if (claim["claim_type"] not in {"form", "historical-sense", "established-sense", "allusion", "name-structure", "authorial-formation"}
                    or claim["lineage"] not in NOMENCLATURE_ORIGIN_LINEAGES or claim["lineage"] == "uncertain"
                    or any(not claim[key].strip() for key in tp_claim_keys - {"notes"})
                    or source.get("tier") not in UPSTREAM_CHINESE_SOURCE_TIERS
                    or source.get("authority_level") not in {"primary", "scholarly", "institutional"}
                    or source.get("language", "").split("-", 1)[0] not in {"zh", "sa", "pi", "multilingual"}):
                errors.append(f"{gid}: TP external evidence is not a qualified Chinese cultural claim/source")
            try:
                datetime.strptime(claim["accessed_at"], "%Y-%m-%d")
            except ValueError:
                errors.append(f"{gid}: TP external claim accessed_at must be YYYY-MM-DD")
            if any(host in source.get("locator", "").lower() for host in ("webnovel.com", "wuxiaworld.com", "novelupdates.com", "qidian.com", "zongheng.com", "17k.com", "jjwxc.net")):
                errors.append(f"{gid}: excluded novel translation/platform source")
        expected_source_ids = sorted({
            row["source_id"] for row in [claims_by_id[key] for key in item_claim_ids] + external_claims
        })
        if member["source_ids"] != expected_source_ids or not expected_source_ids:
            errors.append(f"{gid}/{item_id}: inherited source membership differs from current claims")
        if not isinstance(member["local_anchors"], list) or not member["local_anchors"]:
            errors.append(f"{gid}/{item_id}: inherited member must lock its local anchors")
            continue
        anchor_ids: set[str] = set()
        for lock in member["local_anchors"]:
            if (
                not isinstance(lock, dict)
                or set(lock) != {"anchor", "sha256"}
                or lock.get("anchor") in anchor_ids
                or group_anchors.get(lock.get("anchor")) != lock.get("sha256")
            ):
                errors.append(f"{gid}/{item_id}: inherited member anchor differs from the screened anchor")
                continue
            anchor_ids.add(lock["anchor"])
        if item_id and item_owners[item_id].get("context_anchor") not in anchor_ids:
            errors.append(f"{gid}/{item_id}: inherited member omits the item's current context anchor")
        for key in ids:
            if key.startswith("TP-") and input_anchors is not None and input_anchors.get(key) not in anchor_ids:
                errors.append(f"{gid}/{key}: inherited member omits the TP input's current anchor")
        excerpt = member.get("adjudication_excerpt")
        if not isinstance(excerpt, str) or not excerpt or excerpt not in adjudication_text:
            errors.append(f"{gid}/{item_id}: member disposition is not locatable in the locked A output")
        # A can adopt all of a locked C with explicit differences. Locate the
        # member in the actual reviewed section/table; do not make A reprint C
        # or infer semantic equivalence from claim-text substrings.
        original_member_key = None
        try:
            scope = member["reviewed_scope"]
            if (not isinstance(scope, dict)
                    or set(scope) - {"original_member_token"} != {"artifact", "start_line", "end_line", "sha256"}):
                raise PipelineError("reviewed scope keys mismatch")
            ref = scope["artifact"]
            if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
                raise PipelineError("reviewed scope artifact keys mismatch")
            key = (ref["path"], ref["sha256"])
            if key not in scope_refs:
                raise PipelineError("member scope is outside the original reviewed chain")
            lines = locked_texts[key].splitlines(keepends=True)
            first, last = scope["start_line"], scope["end_line"]
            if type(first) is not int or type(last) is not int or not 1 <= first <= last <= len(lines):
                raise PipelineError("reviewed scope line range is invalid")
            selected = "".join(lines[first - 1:last])
            if sha256_text(selected) != scope["sha256"]:
                raise PipelineError("reviewed scope text hash has drifted")
            tokens = ([item_id] if item_id else []) + [key for key in ids if key.startswith("TP-")]
            boundary = r"[A-Za-z0-9_-]"
            if "original_member_token" in scope:
                # Stable IDs allocated after P/C/A may bind an exact old key or
                # Chinese form. Only the fixed-input census grants this route;
                # PROJECT still checks the full, current one-to-one mapping.
                if (item_id not in (actual_addition_ids or set())
                        or ids != [f"item:{item_id}"]):
                    raise PipelineError("original member mapping requires one actual-addition input")
                token = scope["original_member_token"]
                if (not isinstance(token, str) or not token or token != token.strip()
                        or any(ord(char) < 32 for char in token)
                        or not any(char.isalnum() for char in token)
                        or re.fullmatch(r"(?:NOM-[0-9]+|TP-[0-9]+)", token)):
                    raise PipelineError("original member token must be an exact proposal key or Chinese form")
                # Unicode boundaries also reject a short Chinese substring
                # embedded in another member's longer name.
                tokens, boundary = [token], r"[\w-]"
                # A second path for the same locked bytes is not a new member.
                original_member_key = (producer_hash or "", token)
                if original_member_key in original_member_keys:
                    raise PipelineError("original member token maps to multiple actual additions")
                original_member_keys.add(original_member_key)
            for token in tokens:
                if not re.search(r"(?<!" + boundary + ")" + re.escape(token) + r"(?!" + boundary + ")", selected):
                    raise PipelineError("member is absent from the exact reviewed scope")
        except (PipelineError, KeyError, TypeError) as exc:
            errors.append(f"{gid}/{item_id}: {exc}")
        for claim_id in item_claim_ids:
            claim = claims_by_id[claim_id]
            if claim["status"] != "supported":
                errors.append(f"{gid}/{claim_id}: inherited claim is not currently supported")
            member_claim_ids.add(claim_id)
        for source_id in expected_source_ids:
            source = source_metadata.get(source_id)
            if source is None:
                errors.append(f"{gid}/{item_id}: inherited source metadata is missing for {source_id}")
            else:
                locator = source.get("locator", "")
                # A registry may identify a collection root (e.g. the MOE
                # dictionary). In that case an actual page URL beneath that
                # slash-terminated root locates the source. It does not prove
                # the claim: exact claim locators/meaning remain PROJECT work.
                suffix = r"[^\s\])`<>]*" if locator.endswith("/") else ""
                if not locator or not re.search(
                    re.escape(locator) + suffix + r"(?=$|[\s\])`<>，。；.])", "\n".join(locked_texts.values())
                ):
                    errors.append(f"{gid}/{item_id}: inherited source locator is outside the original P/C/A evidence")
        projection_hash = member.get("projection_sha256")
        if not isinstance(projection_hash, str) or not re.fullmatch(r"[A-F0-9]{64}", projection_hash):
            errors.append(f"{gid}/{item_id}: inherited current projection hash is invalid")
        else:
            try:
                projection = _m2_external_inherited_member_projection(
                    group, member, tables=tables, source_metadata=source_metadata
                )
                if canonical_payload_sha256(projection) != projection_hash:
                    errors.append(f"{gid}/{item_id}: inherited claim/source/limit projection has drifted")
            except (KeyError, TypeError) as exc:
                errors.append(f"{gid}/{item_id}: inherited projection cannot be computed: {exc}")
        member_input_ids.update(ids)
        memberships[item_id or ids[0]] = {
            "group_id": gid,
            "claim_ids": item_claim_ids,
            "name_analysis_ids": item_name_ids,
            "producer_task_id": producer_task,
            "counter_review_task_id": review_task,
            "producer_output_path": role_values.get("producer", {}).get("artifact", {}).get("path", ""),
            "counter_review_output_path": role_values.get("counter_review", {}).get("artifact", {}).get("path", ""),
            "producer_output_sha256": producer_hash or "",
            "counter_review_output_sha256": review_hash or "",
        }
        if original_member_key is not None:
            memberships[item_id]["original_member_key"] = original_member_key
    if member_ids != set(group.get("item_ids", [])):
        errors.append(f"{gid}: inherited members do not exactly match current item attachments")
    if member_claim_ids != group_claim_ids:
        errors.append(f"{gid}: inherited members do not exactly cover current external claims")
    if member_input_ids != set(group.get("input_ids", [])):
        errors.append(f"{gid}: inherited chain cannot absorb unreviewed screening inputs")
    if errors:
        return {}, errors
    return memberships, []


def _m2_inherited_receipt_matches(
    receipts: dict[str, Any],
    receipt_id: str,
    membership: dict[str, Any],
    *,
    role: str,
) -> bool:
    if not receipt_id:
        return True
    row = receipts.get("by_id", {}).get(receipt_id)
    expected_task = (
        membership.get("producer_task_id", "")
        if role == "producer"
        else membership.get("counter_review_task_id", "")
    )
    expected_path = (
        membership.get("producer_output_path", "")
        if role == "producer"
        else membership.get("counter_review_output_path", "")
    )
    expected_hash = (
        membership.get("producer_output_sha256", "")
        if role == "producer"
        else membership.get("counter_review_output_sha256", "")
    )
    return bool(
        row
        and row.get("role") == role
        and row.get("stage") == "M2"
        and row.get("task_id") == expected_task
        and row.get("output_path") == expected_path
        and row.get("output_sha256") == expected_hash
        and row.get("status") == "completed"
    )


def validate_m2_external_screening(manifest: dict[str, Any], critical_sha256: str, *,
                                    item_owners: dict[str, dict[str, str]],
                                    tables: dict[str, list[dict[str, str]]],
                                    context_anchors: dict[str, str],
                                    research_sources_path: Path | None = None,
                                    receipts: dict[str, Any] | None = None) -> dict[str, Any]:
    """Check dispositions and links, never infer literary need from spelling."""
    errors: list[str] = []
    result: dict[str, Any] = {"valid": False, "complete": False, "input_total": 0,
        "disposed_inputs": 0, "external_required_inputs": 0, "external_satisfied_inputs": 0,
        "required_item_ids": set(), "covered_item_ids": set(), "groups": [], "identity_review_group_ids": [],
        "inherited_item_ids": [], "inherited_membership": {}, "inherited_group_ids": [],
        "input_census_sha256": None, "screening_sha256": None, "prior_snapshot": None, "errors": errors}
    try:
        path = _m2_locked_reference(manifest.get("screening_evidence"))
        document = load_json(path)
        if set(document) != {"schema_version", "source_critical_sha256", "input_locks", "tp_source_migration", "prior_snapshot", "dispositions", "notes"} or document["schema_version"] != 2:
            raise PipelineError("M2 screening payload keys/version mismatch")
        prior = document["prior_snapshot"]
        if prior is not None:
            prior_path = _m2_locked_reference(prior)
            required_prior_path = f"data/editorial/history/m2-chinese-nomenclature-snapshot-{prior['sha256']}.json"
            if prior["path"] != required_prior_path or load_json(prior_path).get("status") not in {"captured", "stale"}:
                raise PipelineError("M2 prior snapshot must be an exact immutable historical witness")
            result["prior_snapshot"] = prior
        if document["source_critical_sha256"] != critical_sha256 or manifest["source_critical_sha256"] != critical_sha256:
            raise PipelineError("M2 screening source critical text has drifted")
        if document["input_locks"] != list(M2_EXTERNAL_INPUT_LOCKS):
            raise PipelineError("M2 screening cannot redefine the locked input universe")
        inputs = m2_external_input_census(item_owners)
        result.update(input_total=len(inputs), input_census_sha256=canonical_payload_sha256(inputs), screening_sha256=manifest["screening_evidence"]["sha256"])
        migration = document["tp_source_migration"]
        if critical_sha256 != M2_EXTERNAL_TP_CRITICAL:
            if not isinstance(migration, dict) or not {"from_critical_sha256", "to_critical_sha256", "evidence"} <= set(migration) or set(migration) - {"from_critical_sha256", "to_critical_sha256", "rationale", "evidence"}:
                raise PipelineError("M2 TP snapshot requires an explicit local migration argument")
            if migration["from_critical_sha256"] != M2_EXTERNAL_TP_CRITICAL or migration["to_critical_sha256"] != critical_sha256 or not isinstance(migration["evidence"], list) or not migration["evidence"]:
                raise PipelineError("M2 TP migration identity/evidence differs")
            for ref in migration["evidence"]:
                _m2_locked_reference(ref)
        elif migration is not None:
            raise PipelineError("M2 unchanged TP source must not invent a migration")
        groups = document["dispositions"]
        if not isinstance(groups, list) or not groups:
            raise PipelineError("M2 screening dispositions must be a nonempty array")
        seen: set[str] = set()
        group_ids: set[str] = set()
        origins = {row["claim_id"]: row for row in tables["chinese-origins"]}
        source_metadata: dict[str, dict[str, str]] = {}
        if any(isinstance(group, dict) and "inherited_chain" in group for group in groups):
            if research_sources_path is None:
                raise PipelineError("M2 inherited chains require the current Chinese source registry")
            for row in _read_exact_tsv_rows(
                research_sources_path, RESEARCH_SOURCE_HEADER, label="M2 inherited source registry"
            ):
                if row["source_id"] in source_metadata:
                    raise PipelineError(f"duplicate source ID in inherited source registry: {row['source_id']}")
                source_metadata[row["source_id"]] = row
        inherited_membership: dict[str, dict[str, Any]] = {}
        original_member_targets: dict[tuple[str, str], str] = {}
        actual_addition_ids = {
            value["item_id"] for value in inputs.values()
            if value.get("variants") and all(row["source"] == "actual-addition" for row in value["variants"])
        }
        # Compare identity, not M1 anchor migration, risk or M3 owner promotion.
        historical_items: dict[str, list[dict[str, str]]] = defaultdict(list)
        for ref in M2_EXTERNAL_INPUT_LOCKS[:2]:
            for row in _read_exact_tsv_rows(_m2_locked_reference(ref), NOMENCLATURE_TABLE_SCHEMAS["items"], label="M2 identity witness"):
                historical_items[row["item_id"]].append(row)
        group_keys = {"group_id", "input_ids", "mode", "item_ids", "required_claim_ids", "rationale", "in_book_interpretation", "limits", "evidence", "local_anchors", "destination", "later_translation_guidance", "identity_change", "inherited_chain"}
        prose_keys = {"rationale", "in_book_interpretation", "limits", "later_translation_guidance"}
        for group in groups:
            if not isinstance(group, dict) or not group_keys - prose_keys - {"identity_change", "inherited_chain"} <= set(group) or set(group) - group_keys:
                raise PipelineError("M2 disposition keys mismatch (English candidates are not allowed)")
            gid = group["group_id"]
            if not isinstance(gid, str) or not re.fullmatch(r"M2-SCREEN-[A-Z0-9-]+", gid) or gid in group_ids:
                raise PipelineError("M2 disposition group identity is invalid/duplicate")
            group_ids.add(gid)
            for field in ("input_ids", "item_ids", "required_claim_ids", "evidence", "local_anchors"):
                if not isinstance(group[field], list):
                    raise PipelineError(f"{gid}: {field} must be an array")
            ids = group["input_ids"]
            if not ids or any(not isinstance(key, str) or key not in inputs or key in seen for key in ids) or len(ids) != len(set(ids)):
                raise PipelineError(f"{gid}: missing, unknown or duplicate screening input")
            seen.update(ids)
            targets = group["item_ids"]
            if any(not isinstance(key, str) or key not in item_owners for key in targets) or len(targets) != len(set(targets)):
                raise PipelineError(f"{gid}: unknown/duplicate item attachment")
            # Readable locked evidence and PROJECT review carry literary reasoning.
            # Optional summary slots are not a substitute for that judgment.
            for field in prose_keys & set(group):
                if not isinstance(group[field], str):
                    raise PipelineError(f"{gid}: optional summary {field} must be text")
            if not group["evidence"]:
                raise PipelineError(f"{gid}: no-external is not an unsupported rejection; evidence is required")
            for ref in group["evidence"]:
                evidence_path = _m2_locked_reference(ref)
                if evidence_path == path or evidence_path.name == "source-cleaning-log.md" or evidence_path.name in {"english-precedents.tsv", "rendering-candidates.tsv"}:
                    raise PipelineError(f"{gid}: inadmissible/self-referential Chinese evidence")
            anchors: dict[str, str] = {}
            for lock in group["local_anchors"]:
                if not isinstance(lock, dict) or set(lock) != {"anchor", "sha256"}:
                    raise PipelineError(f"{gid}: local anchor keys mismatch")
                anchor = lock["anchor"]
                if anchor in anchors or anchor not in context_anchors or sha256_text(context_anchors[anchor]) != lock["sha256"]:
                    raise PipelineError(f"{gid}: local source anchor is unknown, duplicate or drifted")
                anchors[anchor] = lock["sha256"]
            mode = group["mode"]
            # Non-structural meaning changes must be declared by the producer;
            # detectable redirections/retirements cannot opt out with false.
            if "identity_change" in group and not isinstance(group["identity_change"], bool):
                raise PipelineError(f"{gid}: identity_change must be boolean")
            identity_change = group.get("identity_change", False)
            original_ids = {inputs[key]["item_id"] for key in ids if "item_id" in inputs[key]}
            if original_ids and mode != "historical-exit" and set(targets) != original_ids:
                identity_change = True
            if mode == "historical-exit" and group["destination"] in item_owners:
                identity_change = True
            for original in original_ids:
                current = item_owners.get(original)
                for witness in historical_items.get(original, []):
                    if (current is None and witness["research_status"] != "deprecated") or (current is not None and (
                        any(current[field] != witness[field] for field in ("zh_form", "kind"))
                        or (current["research_status"] == "deprecated" and witness["research_status"] != "deprecated"))):
                        identity_change = True
            if identity_change:
                result["identity_review_group_ids"].append(gid)
            claims = group["required_claim_ids"]
            if len(claims) != len(set(claims)) or any(key not in origins for key in claims):
                raise PipelineError(f"{gid}: required external claim missing/duplicate")
            if mode not in {"reuse", "new-research", "no-additional-external", "historical-exit"}:
                raise PipelineError(f"{gid}: unknown disposition mode")
            if mode == "historical-exit":
                if claims or targets or group["destination"] not in {"retained-history", "out-of-scope-internal"} | set(item_owners):
                    raise PipelineError(f"{gid}: historical exit needs a real destination, not completion")
            elif group["destination"] is not None:
                raise PipelineError(f"{gid}: active disposition cannot carry an exit destination")
            for key in ids:
                original = inputs[key].get("item_id")
                active = original in item_owners and item_owners[original]["research_status"] != "deprecated"
                if active and original not in targets:
                    raise PipelineError(f"{gid}: an active inventory input cannot silently exit/merge")
                if not active and original and mode != "historical-exit" and not targets:
                    raise PipelineError(f"{gid}: historical inventory input has no retained attachment/destination")
                if mode != "historical-exit" and inputs[key].get("tp") and inputs[key]["anchor"] not in anchors:
                    raise PipelineError(f"{gid}: TP use needs its current local anchor and migration limits")
            for key in targets:
                if item_owners[key]["context_anchor"] not in anchors:
                    raise PipelineError(f"{gid}: attached item lacks current local anchor evidence")
                if item_owners[key]["source_status"] == "source-question":
                    raise PipelineError(f"{gid}: unresolved meaning/source conflict blocks acceptance")
            if mode in {"reuse", "new-research"}:
                if not targets and not ("inherited_chain" in group and all(inputs[key].get("tp") for key in ids)):
                    raise PipelineError(f"{gid}: known required external research is incomplete")
                for claim_id in claims:
                    claim = origins[claim_id]
                    if claim["item_id"] not in targets or claim["status"] != "supported" or claim["claim_type"] in {"novel-sense"}:
                        raise PipelineError(f"{gid}: required cultural evidence is absent or not attached")
                # An empty positive-claim list can close only through the existing
                # independently accepted N1 no-upstream/unresolvable disposition.
                result["required_item_ids"].update(origins[c]["item_id"] for c in claims) if claims else result["required_item_ids"].update(targets)
                result["external_required_inputs"] += len(ids)
            elif claims:
                raise PipelineError(f"{gid}: no-extra/exit cannot waive a declared required external claim")
            if "inherited_chain" in group:
                inherited, inherited_errors = _validate_m2_external_inherited_chain(
                    group,
                    item_owners=item_owners,
                    tables=tables,
                    source_metadata=source_metadata,
                    evidence_refs={
                        (ref["path"], ref["sha256"])
                        for ref in group["evidence"]
                        if isinstance(ref, dict) and set(ref) == {"path", "sha256"}
                    },
                    group_anchors=anchors,
                    input_anchors={key: value["anchor"] for key, value in inputs.items() if value.get("tp")},
                    receipts=receipts,
                    actual_addition_ids=actual_addition_ids,
                )
                errors.extend(inherited_errors)
                if not inherited_errors:
                    result["inherited_group_ids"].append(gid)
                for item_id, membership in inherited.items():
                    if item_id not in item_owners:
                        continue  # TP-only guidance is governed by the group, not a NOM dossier.
                    if item_id in inherited_membership:
                        errors.append(f"{gid}/{item_id}: item is assigned to multiple inherited chains")
                    original_key = membership.get("original_member_key")
                    if original_key is not None:
                        if original_key in original_member_targets and original_member_targets[original_key] != item_id:
                            errors.append(f"{gid}/{item_id}: original member token maps to multiple actual additions")
                        original_member_targets[original_key] = item_id
                    inherited_membership[item_id] = membership
            result["covered_item_ids"].update(targets)
            result["groups"].append(group)
            result["disposed_inputs"] += len(ids)
        if seen != set(inputs):
            raise PipelineError(f"M2 screening missing inputs: {sorted(set(inputs) - seen)[:12]}")
        active_ids = {key for key,row in item_owners.items() if row["research_status"] != "deprecated"}
        if not active_ids <= result["covered_item_ids"]:
            raise PipelineError("M2 screening omits actual formal additions/active attachments")
        result.update(
            valid=not errors,
            complete=True,
            disposed_inputs=len(seen),
            groups=groups,
            inherited_item_ids=sorted(inherited_membership),
            inherited_membership=inherited_membership,
        )
    except (PipelineError, OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(str(exc))
    result["required_item_ids"] = sorted(result["required_item_ids"])
    result["covered_item_ids"] = sorted(result["covered_item_ids"])
    return result


def validate_m2_external_project_artifacts(report: dict[str, Any], receipts: dict[str, Any], document: dict[str, Any]) -> list[str]:
    """Bind full production, full positive/identity review and actual negative checks."""
    errors: list[str] = []
    try:
        rows = [receipts["by_id"][document[key]] for key in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
        artifacts = [load_json(ROOT / row["output_path"]) for row in rows]
        common = {"schema_version", "stage", "scope_id", "task_id"}
        specifics = [{"subject_sha256", "screening_sha256"}, {"producer_output_sha256", "group_reviews"}, {"review_output_sha256", "group_adjudications"}]
        for art,row,extra in zip(artifacts,rows,specifics,strict=True):
            if not common | extra <= set(art) or art["schema_version"] != 2 or art["stage"] != "M2" or art["scope_id"] != "PROJECT" or art["task_id"] != row["task_id"]:
                raise PipelineError("M2 v2 PROJECT artifact structure/real task identity differs")
            if _receipt_output_path_is_staging(row["output_path"]):
                raise PipelineError("M2 v2 PROJECT evidence is still in staging")
        producer, review, adjudication = artifacts
        if producer["subject_sha256"] != governed_subject_sha256(document) or producer["screening_sha256"] != report["external_screening"]["screening_sha256"]:
            raise PipelineError("M2 v2 PROJECT producer does not bind the complete screening")
        if review["producer_output_sha256"] != rows[0]["output_sha256"] or adjudication["review_output_sha256"] != rows[1]["output_sha256"]:
            raise PipelineError("M2 v2 PROJECT artifacts do not examine the locked review chain")
        screening = report["external_screening"]
        group_records = {g["group_id"]: g for g in screening["groups"]}
        groups = {gid: canonical_payload_sha256(g) for gid, g in group_records.items()}
        # For inherited groups these records review the exact current projection
        # against old P/C/A, not a new round of source/novel research. They must
        # still bind every positive member; an omitted review is not approval.
        required = {gid for gid, g in group_records.items()
                    if g["mode"] in {"reuse", "new-research"} or g.get("identity_change")}
        required.update(screening["identity_review_group_ids"])
        checked: dict[str, set[str]] = {}
        for art, field, disposition in ((review,"group_reviews","pass"),(adjudication,"group_adjudications","accepted")):
            judgments = art[field]
            if not isinstance(judgments, list):
                raise PipelineError("M2 v2 PROJECT judgment coverage differs")
            seen = set()
            for judgment in judgments:
                if not isinstance(judgment, dict) or not {"group_id", "record_sha256", "disposition"} <= set(judgment):
                    raise PipelineError("M2 v2 PROJECT judgment structure differs")
                gid = judgment["group_id"]
                if gid not in groups or gid in seen or judgment["record_sha256"] != groups[gid] or judgment["disposition"] != disposition:
                    raise PipelineError("M2 v2 PROJECT missing, duplicate, changed or unaccepted judgment")
                seen.add(gid)
                all_inputs = set(group_records[gid]["input_ids"])
                actual = judgment.get("checked_input_ids", group_records[gid]["input_ids"])
                if (not isinstance(actual, list) or not actual or any(not isinstance(key, str) for key in actual)
                    or len(actual) != len(set(actual)) or not set(actual) <= all_inputs):
                    raise PipelineError("M2 v2 PROJECT checked input coverage is missing, duplicate or unknown")
                actual_set = set(actual)
                if gid in required and actual_set != all_inputs:
                    raise PipelineError("M2 v2 PROJECT required positive/identity review coverage differs")
                if field == "group_reviews":
                    checked[gid] = actual_set
                elif checked.get(gid) != actual_set:
                    raise PipelineError("M2 v2 PROJECT adjudication coverage differs from actual review")
            if not required <= seen or (field == "group_adjudications" and seen != set(checked)):
                raise PipelineError("M2 v2 PROJECT judgment coverage differs: required or checked groups missing")
    except (PipelineError, KeyError, TypeError, OSError, ValueError) as exc:
        errors.append(str(exc))
    return errors


def require_m2_external_acceptance_for_m3(snapshot_path: Path) -> dict[str, Any]:
    """Read the formal current projection; a captured flag alone never authorizes M3."""
    if snapshot_path.resolve() != M2_NOMENCLATURE_SNAPSHOT_PATH.resolve():
        raise PipelineError("M3 v2 requires the formally accepted M2 snapshot path")
    *_, corpus, critical_sha256 = _current_corpus_for_assembly()
    report = validate_nomenclature(corpus, critical_sha256, _chinese_only=True)
    snapshot = validate_m2_nomenclature_snapshot(report, critical_sha256, snapshot_path=snapshot_path)
    gate = load_json(GATE_PATH)
    decisions = validate_editorial_decisions(gate)
    locks = validate_gate_artifact_locks(gate, decisions)
    alignment = validate_chinese_alignment(corpus)
    try:
        from scripts.m2_recovery_successor import m0_external_route_compatibility
    except ModuleNotFoundError:
        from m2_recovery_successor import m0_external_route_compatibility
    try:
        foundation = m0_external_route_compatibility(sys.modules[__name__], None, validate_task_receipts())
    except (PipelineError, OSError, ValueError, KeyError, TypeError) as exc:
        raise PipelineError("M3 v2 requires the exact accepted M0 technical inheritance: " + str(exc)) from exc
    if not foundation.get("valid") or not report.get("valid") or not snapshot.get("complete") or not alignment.get("complete_for_translation") or not alignment.get("valid") or not all(decisions.get(key) and locks["verified"].get(key) for key in ("local_source_structure_policy_accepted", "target_language_confirmed", "intended_use_confirmed", "full_text_alignment_completed", "chinese_nomenclature_research_completed")):
        raise PipelineError("M3 v2 requires independently accepted current M1 and M2, with locked formal projection")
    return report


def _preflight_m2_external_receipts(receipt_path: Path, *, project: bool) -> None:
    *_, corpus, critical_sha256 = _current_corpus_for_assembly()
    report = validate_nomenclature(corpus, critical_sha256, receipt_path=receipt_path, _chinese_only=True)
    if not report.get("valid") or not report.get("chinese_research_complete"):
        raise PipelineError("M2 v2 receipt preflight requires complete argued screening and valid required N1 evidence: " + "; ".join(report["errors"][:12]))
    if project:
        receipts = validate_task_receipts(receipt_path)
        doc = m2_nomenclature_snapshot_document(report, critical_sha256)
        chain = resolve_accepted_receipt_scope(receipts, stage="M2", scope_id="PROJECT", subject_sha256=governed_subject_sha256(doc))
        if not chain["valid"]:
            raise PipelineError("M2 v2 PROJECT receipt preflight: " + "; ".join(chain["errors"]))
        adjudication = receipts["by_id"][chain["adjudication_receipt_id"]]
        review = receipts["by_id"][adjudication["review_of_receipt_id"]]
        producer = receipts["by_id"][review["review_of_receipt_id"]]
        doc.update(producer_receipt_id=producer["receipt_id"], review_receipt_id=review["receipt_id"], adjudication_receipt_id=adjudication["receipt_id"], dossier_path=producer["output_path"])
        errors = validate_m2_external_project_artifacts(report, receipts, doc)
        if errors:
            raise PipelineError("M2 v2 PROJECT receipt preflight: " + "; ".join(errors))


def assemble_m2_external_ledgers(corpus: Corpus, critical_sha256: str, *, nomenclature_dir: Path,
                                 manifest_path: Path, research_sources_path: Path,
                                 receipt_path: Path, coverage_path: Path | None = None) -> dict[str, Any]:
    """Assemble only the ready v2 manifest; preserve old N0 and item histories."""
    report = validate_nomenclature(corpus, critical_sha256, nomenclature_dir=nomenclature_dir,
        manifest_path=manifest_path, research_sources_path=research_sources_path,
        receipt_path=receipt_path, coverage_path=coverage_path, _chinese_only=True)
    if not report["valid"] or not report["external_screening"]["complete"] or not report["required_external_research_complete"]:
        raise PipelineError("M2 v2 assembly failed before any write: " + "; ".join(report["errors"][:12]))
    manifest = load_json(manifest_path)
    proposed = {**manifest, "inventory_frozen": True, "chinese_research_complete": True}
    with tempfile.TemporaryDirectory(prefix="m2-v2-assembly-", dir=manifest_path.parent) as name:
        candidate = Path(name) / "manifest.json"
        write_json(candidate, proposed)
        check = validate_nomenclature(corpus, critical_sha256, nomenclature_dir=nomenclature_dir,
            manifest_path=candidate, research_sources_path=research_sources_path,
            receipt_path=receipt_path, coverage_path=coverage_path, _chinese_only=True)
        if not check["valid"] or not check["chinese_research_complete"]:
            raise PipelineError("M2 v2 assembled candidate failed final validation")
        atomic_write_bytes(manifest_path, candidate.read_bytes())
    return check


def _m2_successor_formal_paths() -> list[Path]:
    return [TASK_RECEIPTS_PATH, RESEARCH_SOURCES_PATH, NOMENCLATURE_MANIFEST_PATH,
            N0_INVENTORY_COVERAGE_PATH, M2_NOMENCLATURE_SNAPSHOT_PATH,
            M3_NAMING_SNAPSHOT_PATH, PILOT_APPROVAL_PATH, STYLE_FREEZE_PATH,
            GATE_PATH, TERMBASE_MANIFEST_PATH,
            ROOT / "docs/editorial/translation-style-guide.md",
            ROOT / "docs/editorial/taste-profile.md",
            *(NOMENCLATURE_DIR / f"{name}.tsv" for name in NOMENCLATURE_TABLE_SCHEMAS),
            *(TERMBASE_DIR / f"{name}.tsv" for name in TERMBASE_TABLE_SCHEMAS)]


def _accepted_control_chain_ids(
    rows: list[dict[str, str]], document: dict[str, Any], stage: str, scope: str,
) -> set[str]:
    by_id = {row["receipt_id"]: row for row in rows}
    ids = [document.get(field) for field in
           ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
    chain = [by_id.get(rid, {}) for rid in ids]
    if (len(set(ids)) != 3
            or [row.get("role") for row in chain] != ["producer", "counter-reviewer", "adjudicator"]
            or [row.get("status") for row in chain] != ["completed", "completed", "accepted"]
            or len({row.get("task_id") for row in chain}) != 3
            or any(row.get("stage") != stage or row.get("scope_id") != scope for row in chain)
            or chain[1].get("review_of_receipt_id") != ids[0]
            or chain[2].get("review_of_receipt_id") != ids[1]
            or [row["receipt_id"] for row in rows if row["stage"] == stage
                and row["scope_id"] == scope and row["status"] == "accepted"
                and row["role"] == "adjudicator"] != [ids[2]]):
        raise PipelineError(f"Accepted successor requires one exact current chain: {stage}/{scope}")
    return set(ids)


def _m2_successor_closure_ids(
    rows: list[dict[str, str]], originals: dict[Path, bytes],
) -> set[str]:
    closed: set[str] = set()
    for path, status, stage, scope in (
        (M2_NOMENCLATURE_SNAPSHOT_PATH, "captured", "M2", "PROJECT"),
        (M3_NAMING_SNAPSHOT_PATH, "captured", "M3", "PROJECT"),
        (PILOT_APPROVAL_PATH, "approved", "M4", "PROJECT-M4-PILOT"),
        (STYLE_FREEZE_PATH, "frozen", "M4", "PROJECT-M4-STYLE"),
    ):
        doc = json.loads(originals[path])
        if doc.get("status") == "not-started" and stage == "M4":
            continue
        if doc.get("status") != status:
            raise PipelineError("M2 accepted successor requires accepted M2/M3 and completed or absent M4")
        closed.update(_accepted_control_chain_ids(rows, doc, stage, scope))
    return closed


def _prepare_m2_accepted_successor_registry(
    official: list[dict[str, str]], proposed: list[dict[str, str]],
    originals: dict[Path, bytes],
) -> set[str]:
    prefix, incoming = proposed[:len(official)], proposed[len(official):]
    if ([row["receipt_id"] for row in prefix] != [row["receipt_id"] for row in official]
            or len(incoming) != 3
            or {row["role"] for row in incoming} != {"producer", "counter-reviewer", "adjudicator"}
            or any(row["stage"] != "M2" or row["scope_id"] != "PROJECT" for row in incoming)
            or len({row["receipt_id"] for row in proposed}) != len(proposed)):
        raise PipelineError("M2 accepted successor preserves row order and appends only one new PROJECT chain")
    required = _m2_successor_closure_ids(official, originals)
    immutable = set(TASK_RECEIPT_HEADER) - {"status", "notes"}
    changed = set()
    for before, after in zip(official, prefix, strict=True):
        if any(before[key] != after[key] for key in immutable):
            raise PipelineError("M2 accepted successor cannot rewrite historical provenance")
        if before != after:
            if (before["receipt_id"] not in required or after["status"] not in {"stale", "superseded"}
                    or not after["notes"].strip() or after["notes"] == before["notes"]):
                raise PipelineError("M2 accepted successor permits only documented dependent-chain closure")
            changed.add(before["receipt_id"])
    if changed != required:
        raise PipelineError("M2 accepted successor must close exactly the current M2/M3 PROJECT and M4 chains")
    return required


def _m2_signed_successor_inputs(
    producer: dict[str, str], document: dict[str, Any], candidate_root: Path,
) -> tuple[dict[Path, bytes], dict[Path, bytes]]:
    """Resolve exact prestate and candidate bytes from the actual literary P.

    This extends the existing P input lock, not the acceptance/receipt schema.
    The registry is validated separately: signing its final P/C/A hashes inside
    their own input would create a cycle.
    """
    dossier = load_json(_m2_locked_reference({
        "path": producer["output_path"], "sha256": producer["output_sha256"],
    }))
    ref = dossier.get("input_manifest", {})
    if (dossier.get("task_id") != producer["task_id"]
            or dossier.get("subject_sha256") != governed_subject_sha256(document)
            or ref.get("sha256") != producer["input_sha256"]
            or dossier.get("candidate_root") != candidate_root.relative_to(ROOT).as_posix()):
        raise PipelineError("M2 successor exact literary P/input/root binding mismatch")
    manifest = load_json(_m2_locked_reference(ref))
    for key, value in {"stage": "M2", "scope_id": "PROJECT",
                       "subject_sha256": governed_subject_sha256(document),
                       "chinese_projection_sha256": document["chinese_projection_sha256"],
                       "screening_sha256": document["screening_sha256"]}.items():
        if manifest.get(key) != value:
            raise PipelineError(f"M2 successor signed manifest {key} mismatch")
    declaration = manifest.get("accepted_successor", {})
    if (not isinstance(declaration, dict)
            or declaration.get("preserved_name_english_fields") != list(M2_NAME_ENGLISH_FIELDS)
            or not isinstance(declaration.get("predecessor_files"), list)):
        raise PipelineError("M2 successor P must sign exact predecessors and the stage-owned NAME splice")
    originals: dict[Path, bytes] = {}
    formal_paths = {path.resolve(): path for path in _m2_successor_formal_paths()}
    for entry in declaration["predecessor_files"]:
        if not isinstance(entry, dict) or set(entry) != {"formal_path", "path", "sha256"}:
            raise PipelineError("M2 successor predecessor reference keys mismatch")
        target = (ROOT / entry["formal_path"]).resolve()
        formal = formal_paths.get(target)
        if (formal is None or formal in originals
                or entry["formal_path"] != formal.relative_to(ROOT).as_posix()):
            raise PipelineError("M2 successor predecessor target is unexpected or duplicate")
        source = _m2_locked_reference({key: entry[key] for key in ("path", "sha256")})
        if source == target:
            raise PipelineError("M2 successor predecessor witness must survive the formal replacement")
        originals[formal] = source.read_bytes()
    if set(originals) != set(_m2_successor_formal_paths()):
        raise PipelineError("M2 successor exact predecessor set is incomplete")
    files = manifest.get("candidate_files", [])
    locks = load_json(_m2_locked_reference(dossier.get("candidate_output_locks")))
    outputs = locks.get("files", [])
    expected = [candidate_root / "nomenclature/manifest.json",
                candidate_root / "nomenclature/n0-inventory-coverage.tsv",
                candidate_root / "research/sources.tsv",
                *(candidate_root / f"nomenclature/{name}.tsv" for name in NOMENCLATURE_TABLE_SCHEMAS)]
    candidates = {}
    for path in expected:
        relative = path.relative_to(ROOT).as_posix()
        inputs = [entry for entry in files if isinstance(entry, dict) and entry.get("path") == relative]
        signed_outputs = [entry for entry in outputs if isinstance(entry, dict) and entry.get("path") == relative]
        if (len(inputs) != 1 or len(signed_outputs) != 1
                or inputs[0].get("sha256") != signed_outputs[0].get("sha256")):
            raise PipelineError(f"M2 successor candidate lacks exact P input/output binding: {relative}")
        candidates[path] = _m2_locked_reference({key: inputs[0][key] for key in ("path", "sha256")}).read_bytes()
    return originals, candidates


def _m2_accepted_successor_evidence(
    snapshot: dict[str, Any], receipts: dict[str, Any],
) -> tuple[dict[Path, bytes], dict[Path, bytes]]:
    """Use the accepted new M2 P's exact old state, not an arbitrary stale file."""
    chain = validate_codex_artifact_receipts(
        snapshot, receipts, stage="M2", scope_id="PROJECT", producer_required=True,
        review_required=True, acceptance_required=True, subject_sha256=governed_subject_sha256(snapshot),
    )
    if (snapshot.get("status") != "captured" or snapshot.get("schema_version") != 2
            or not receipts.get("valid") or chain["errors"] or not chain["receipt_chain_accepted"]):
        raise PipelineError("M2 successor evidence requires the actual accepted new PROJECT chain")
    row = receipts["by_id"][snapshot["producer_receipt_id"]]
    producer = load_json(_m2_locked_reference({"path": row["output_path"], "sha256": row["output_sha256"]}))
    root = producer.get("candidate_root")
    if not isinstance(root, str) or Path(root).is_absolute():
        raise PipelineError("M2 successor evidence lacks a relative candidate root")
    candidate_root = (ROOT / root).resolve()
    if not candidate_root.is_relative_to(ROOT.resolve()):
        raise PipelineError("M2 successor candidate root escapes the workspace")
    originals, candidates = _m2_signed_successor_inputs(row, snapshot, candidate_root)
    old = json.loads(originals[M2_NOMENCLATURE_SNAPSHOT_PATH])
    prior = snapshot.get("prior_snapshot")
    prior_path = _m2_locked_reference(prior)
    expected = M2_NOMENCLATURE_SNAPSHOT_PATH.parent / "history" / (
        f"{M2_NOMENCLATURE_SNAPSHOT_PATH.stem}-{sha256_bytes(originals[M2_NOMENCLATURE_SNAPSHOT_PATH])}.json")
    if (prior_path != expected.resolve() or prior_path.read_bytes() != originals[M2_NOMENCLATURE_SNAPSHOT_PATH]
            or old.get("status") != "captured"
            or old.get("source_critical_sha256") != snapshot.get("source_critical_sha256")):
        raise PipelineError("M2 successor evidence does not identify its exact captured predecessor")
    old_rows = list(csv.DictReader(io.StringIO(originals[TASK_RECEIPTS_PATH].decode("utf-8-sig")), delimiter="\t"))
    closed = _m2_successor_closure_ids(old_rows, originals)
    for before in old_rows:
        if before["receipt_id"] not in closed:
            continue
        after = receipts["by_id"].get(before["receipt_id"], {})
        if (after.get("status") not in {"stale", "superseded"}
                or any(before[key] != after.get(key) for key in TASK_RECEIPT_HEADER if key not in {"status", "notes"})):
            raise PipelineError("M2 successor evidence lacks its exact closed predecessor chains")
    return originals, candidates


def _m3_inherited_m2_input_sha256(
    *, producer: dict[str, Any], producer_receipt: dict[str, str],
    review_receipt: dict[str, str], adjudication_receipt: dict[str, str],
    batch_id: str, item_inputs: list[dict[str, str]], receipts: dict[str, Any],
    snapshot_path: Path, tables: dict[str, list[dict[str, str]]],
    research_source_metadata: dict[str, dict[str, str]],
) -> str:
    """Retain an unchanged package's signed manifest across a local M2 repair.

    The caller has already checked current M2 acceptance. Full current item
    subjects, source metadata, owners, renderings and uses are still checked by
    the ordinary package validator below; no global hash field is dropped.
    """
    snapshot = load_json(snapshot_path)
    originals, _ = _m2_accepted_successor_evidence(snapshot, receipts)
    _m3_verify_unchanged_m2_dependencies(
        originals, {row["item_id"] for row in item_inputs}, tables, research_source_metadata)
    old_snapshot = json.loads(originals[M2_NOMENCLATURE_SNAPSHOT_PATH])
    old_registry = {row["receipt_id"]: row for row in csv.DictReader(
        io.StringIO(originals[TASK_RECEIPTS_PATH].decode("utf-8-sig")), delimiter="\t")}
    for row in (producer_receipt, review_receipt, adjudication_receipt):
        if old_registry.get(row["receipt_id"]) != {field: row[field] for field in TASK_RECEIPT_HEADER}:
            raise PipelineError("M3 M2-input inheritance requires the exact unchanged old package chain")
    ref = producer.get("input_manifest", {})
    path = ref.get("formal_target_path") or ref.get("path")
    manifest = load_json(_m2_locked_reference({"path": path, "sha256": ref.get("sha256")}))
    expected = {"schema_version": 1, "stage": "M3", "batch_id": batch_id,
                "m2_snapshot_sha256": sha256_bytes(originals[M2_NOMENCLATURE_SNAPSHOT_PATH]),
                "m2_chinese_projection_sha256": old_snapshot["chinese_projection_sha256"],
                "item_inputs": item_inputs}
    digest = canonical_payload_sha256(manifest)
    if (manifest != expected or producer_receipt.get("input_sha256") != digest
            or producer.get("input_manifest_sha256") != digest
            or ref.get("canonical_payload_sha256", digest) != digest):
        raise PipelineError("M3 inherited manifest must retain exact old M2 and unchanged complete item inputs")
    return digest


def _m3_verify_unchanged_m2_dependencies(
    originals: dict[Path, bytes], item_ids: set[str],
    tables: dict[str, list[dict[str, str]]], source_metadata: dict[str, dict[str, str]],
) -> None:
    """Unchanged item hashes alone do not cover shared Chinese source facts."""
    old_manifest = json.loads(originals[NOMENCLATURE_MANIFEST_PATH])
    new_manifest = load_json(NOMENCLATURE_MANIFEST_PATH)
    groups = []
    for manifest in (old_manifest, new_manifest):
        screening = load_json(_m2_locked_reference(manifest["screening_evidence"]))
        groups.append({group["group_id"]: group for group in screening["dispositions"]
                       if item_ids & set(group["item_ids"])})
    if groups[0] != groups[1]:
        raise PipelineError("M3 input inheritance cannot conceal changed Chinese screening dependencies")
    # Retained, unselected historical origins are protected by the ordinary
    # complete item subject. They need not have a currently registered source.
    # Conversely, a shared group's OTHER members are genuine dependencies even
    # when their item IDs are outside this M3 package.
    claim_ids: set[str] = set()
    source_ids: set[str] = set()
    for group in groups[0].values():
        claim_ids.update(group["required_claim_ids"])
        for member in group.get("inherited_chain", {}).get("members", []):
            claim_ids.update(member["claim_ids"])
            source_ids.update(member["source_ids"])
            source_ids.update(claim["source_id"] for claim in member["external_claims"])
    old_claims = {row["claim_id"]: row for row in csv.DictReader(io.StringIO(
        originals[NOMENCLATURE_DIR / "chinese-origins.tsv"].decode("utf-8-sig")), delimiter="\t")}
    current_claims = {row["claim_id"]: row for row in tables["chinese-origins"]}
    claim_fields = set(NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"]) - {"evidence_receipt_id"}
    for claim_id in sorted(claim_ids):
        before, after = old_claims.get(claim_id), current_claims.get(claim_id)
        if (before is None or after is None
                or any(before.get(field) != after.get(field) for field in claim_fields)):
            raise PipelineError(f"M3 input inheritance cannot conceal a changed Chinese claim: {claim_id}")
        if before["source_id"]:
            source_ids.add(before["source_id"])
    old_sources = {row["source_id"]: row for row in csv.DictReader(
        io.StringIO(originals[RESEARCH_SOURCES_PATH].decode("utf-8-sig")), delimiter="\t")}
    for source_id in sorted(source_ids):
        current = source_metadata.get(source_id, {})
        if source_id not in old_sources or old_sources[source_id] != {
                field: current.get(field) for field in RESEARCH_SOURCE_HEADER}:
            raise PipelineError(f"M3 input inheritance cannot conceal a changed Chinese source: {source_id}")


def _m3_post_m2_successor_prestate() -> dict[Path, bytes]:
    """Recognize only the immediate, signed and atomically invalidated state."""
    snapshot = load_json(M2_NOMENCLATURE_SNAPSHOT_PATH)
    receipts = validate_task_receipts()
    originals, candidates = _m2_accepted_successor_evidence(snapshot, receipts)
    old_rows = list(csv.DictReader(io.StringIO(originals[TASK_RECEIPTS_PATH].decode("utf-8-sig")), delimiter="\t"))
    rows = _read_exact_tsv_rows(TASK_RECEIPTS_PATH, TASK_RECEIPT_HEADER, label="post-M2 registry")
    _prepare_m2_accepted_successor_registry(old_rows, rows, originals)
    expected_controls = _m3_successor_control_payloads(originals)
    gate = json.loads(expected_controls[GATE_PATH])
    gate["artifact_locks"]["chinese_nomenclature_research_completed"] = [
        {"path": M2_NOMENCLATURE_SNAPSHOT_PATH.relative_to(ROOT).as_posix(),
         "sha256": sha256_bytes(M2_NOMENCLATURE_SNAPSHOT_PATH.read_bytes())}, snapshot["prior_snapshot"]]
    expected_controls[GATE_PATH] = (json.dumps(gate, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    for path, raw in expected_controls.items():
        if not path.is_file() or path.read_bytes() != raw:
            raise PipelineError(f"M3 successor is not the exact post-M2 invalidated control state: {path}")
    candidate_root = next(path.parent.parent for path in candidates if path.name == "name-analysis.tsv")
    for path, old_raw in originals.items():
        if path in {TASK_RECEIPTS_PATH, M2_NOMENCLATURE_SNAPSHOT_PATH, GATE_PATH,
                    M3_NAMING_SNAPSHOT_PATH, PILOT_APPROVAL_PATH, STYLE_FREEZE_PATH}:
            continue
        if path.is_relative_to(NOMENCLATURE_DIR):
            candidate = candidate_root / "nomenclature" / path.name
        elif path == RESEARCH_SOURCES_PATH:
            candidate = candidate_root / "research/sources.tsv"
        else:
            candidate = None
        expected_raw = candidates[candidate] if candidate in candidates else old_raw
        if path == NOMENCLATURE_DIR / "name-analysis.tsv":
            current_rows = list(csv.DictReader(io.StringIO(old_raw.decode("utf-8-sig")), delimiter="\t"))
            candidate_rows = list(csv.DictReader(io.StringIO(expected_raw.decode("utf-8-sig")), delimiter="\t"))
            # The candidate's old M2 placeholders were checked on installation;
            # the current English fields must still be the captured old M3 ones.
            spliced = _m2_successor_name_splice(current_rows, candidate_rows, candidate_rows)
            expected_raw = _tsv_rows_text(NOMENCLATURE_TABLE_SCHEMAS["name-analysis"], spliced).encode("utf-8")
        if path.read_bytes() != expected_raw:
            raise PipelineError(f"M3 successor formal state differs from the signed M2 result: {path}")
    return originals


def _assemble_m2_external_repair(candidate_root: Path, *, captured_at: str | None,
                                 dry_run: bool, accepted_successor: bool = False) -> dict[str, Any]:
    """Use the existing repair transaction for v2, without v1 recovery quotas."""
    candidate_nom = candidate_root / "nomenclature"
    candidate_registry = candidate_root / "task-receipts.tsv"
    candidate_sources = candidate_root / "research/sources.tsv"
    originals = {path: path.read_bytes() for path in _m2_successor_formal_paths()} if accepted_successor else {}
    candidate_inputs = {path: path.read_bytes() for path in (
        candidate_registry, candidate_sources, candidate_nom / "manifest.json",
        candidate_nom / "n0-inventory-coverage.tsv",
        *(candidate_nom / f"{name}.tsv" for name in NOMENCLATURE_TABLE_SCHEMAS))}
    _, _, _, _, corpus, critical = _current_corpus_for_assembly()
    official = _read_exact_tsv_rows(TASK_RECEIPTS_PATH, TASK_RECEIPT_HEADER, label="official registry")
    proposed = _read_exact_tsv_rows(candidate_registry, TASK_RECEIPT_HEADER, label="v2 registry")
    if accepted_successor:
        current = validate_nomenclature(corpus, critical)
        old_m2 = validate_m2_nomenclature_snapshot(current, critical)
        old_m3 = validate_m3_naming_snapshot(current, critical)
        pilot = validate_pilot_approval(corpus, critical, entry_authorized=True, path=PILOT_APPROVAL_PATH)
        style = validate_style_freeze(entry_authorized=True, pilot_report=pilot, path=STYLE_FREEZE_PATH)
        gate_doc = load_json(GATE_PATH)
        gate_decisions = validate_editorial_decisions(gate_doc)
        gate_locks = validate_gate_artifact_locks(gate_doc, gate_decisions)
        needed = ["chinese_nomenclature_research_completed", "english_naming_system_approved"]
        for control, decision in ((pilot, "pilot_translation_approved"), (style, "style_guide_frozen")):
            if not control["valid"] or (control["status"] != "not-started" and not control["complete"]):
                raise PipelineError("M2 accepted successor requires valid completed or absent M4 controls")
            if control["complete"]:
                needed.append(decision)
        if (not current["valid"] or not old_m2["complete"] or not old_m3["complete"]
                or not all(gate_decisions[key] and gate_locks["verified"].get(key) for key in needed)):
            raise PipelineError("M2 accepted successor requires the actual accepted M2/M3 predecessor")
        _prepare_m2_accepted_successor_registry(official, proposed, originals)
    by_id = {row["receipt_id"]: row for row in proposed}
    if len(by_id) != len(proposed) or not {row["receipt_id"] for row in official} <= set(by_id):
        raise PipelineError("M2 v2 transaction removes or duplicates historical receipt identity")
    for row in official:
        after = by_id[row["receipt_id"]]
        immutable = set(TASK_RECEIPT_HEADER) - {"status", "notes"}
        if any(row[key] != after[key] for key in immutable):
            raise PipelineError("M2 v2 transaction rewrites task identity or historical chain evidence")
        if not accepted_successor and row != after and (row["stage"] != "M2" or after["status"] not in {"stale", "superseded"}):
            raise PipelineError("M2 v2 transaction may only lifecycle-close old M2 rows; M0/M1 remain unchanged")
    incoming = set(by_id) - {row["receipt_id"] for row in official}
    if any(by_id[rid]["stage"] != "M2" or by_id[rid]["scope_id"].startswith("M2-N0-") for rid in incoming):
        raise PipelineError("M2 v2 transaction cannot append old N0 approvals or non-M2 receipts")
    receipts = validate_task_receipts(candidate_registry)
    if not receipts["valid"]:
        raise PipelineError("M2 v2 transaction has invalid receipts: " + "; ".join(receipts["errors"][:8]))
    if (candidate_nom / "n0-inventory-coverage.tsv").read_bytes() != N0_INVENTORY_COVERAGE_PATH.read_bytes():
        raise PipelineError("M2 v2 transaction must retain the historical N0 ledger unchanged")
    for name in ("english-precedents", "rendering-candidates"):
        if (candidate_nom / f"{name}.tsv").read_bytes() != (NOMENCLATURE_DIR / f"{name}.tsv").read_bytes():
            raise PipelineError("M2 v2 transaction cannot modify historical English candidates")
    report = validate_nomenclature(corpus, critical, nomenclature_dir=candidate_nom,
        research_sources_path=candidate_sources, receipt_path=candidate_registry,
        coverage_path=candidate_nom / "n0-inventory-coverage.tsv", _chinese_only=True,
        _m2_successor_candidate=accepted_successor)
    if not report["valid"] or not report["chinese_research_complete"]:
        raise PipelineError("M2 v2 transaction requires complete current Chinese evidence: " + "; ".join(report["errors"][:12]))
    _validate_m2_external_v2_source_registry(
        candidate_sources,
        candidate_origin_path=candidate_nom / "chinese-origins.tsv",
        candidate_report=report,
    )
    try:
        from scripts.m2_recovery_successor import m0_external_route_compatibility
    except ModuleNotFoundError:
        from m2_recovery_successor import m0_external_route_compatibility
    foundation = m0_external_route_compatibility(sys.modules[__name__], None, receipts)
    alignment = validate_chinese_alignment(corpus)
    gate = load_json(GATE_PATH)
    decisions = validate_editorial_decisions(gate)
    locks = validate_gate_artifact_locks(gate, decisions)
    core_decisions = ("local_source_structure_policy_accepted", "target_language_confirmed", "intended_use_confirmed", "full_text_alignment_completed")
    if not foundation.get("valid") or not alignment.get("valid") or not alignment.get("complete_for_translation") or not all(decisions[key] and locks["verified"].get(key) for key in core_decisions):
        raise PipelineError("M2 v2 transaction cannot weaken M0 or relabel incomplete M1")
    if not accepted_successor and (decisions["chinese_nomenclature_research_completed"] or decisions["english_naming_system_approved"]):
        raise PipelineError("M2 v2 transaction requires the old M2 decision reopened and no accepted M3")
    prior = report["external_screening"]["prior_snapshot"]
    if load_json(M2_NOMENCLATURE_SNAPSHOT_PATH).get("status") != ("captured" if accepted_successor else "stale") or prior is None or prior["sha256"] != sha256_bytes(M2_NOMENCLATURE_SNAPSHOT_PATH.read_bytes()):
        raise PipelineError("M2 v2 transaction requires the exact archived stale predecessor")
    _m2_locked_reference(prior)
    doc = m2_nomenclature_snapshot_document(report, critical)
    chain = resolve_accepted_receipt_scope(receipts, stage="M2", scope_id="PROJECT", subject_sha256=governed_subject_sha256(doc))
    if not chain["valid"]:
        raise PipelineError("M2 v2 transaction PROJECT chain is invalid: " + "; ".join(chain["errors"]))
    adjudication = receipts["by_id"][chain["adjudication_receipt_id"]]
    review = receipts["by_id"][adjudication["review_of_receipt_id"]]
    producer = receipts["by_id"][review["review_of_receipt_id"]]
    if accepted_successor:
        signed_originals, signed_candidates = _m2_signed_successor_inputs(producer, doc, candidate_root)
        if signed_originals != originals:
            raise PipelineError("M2 successor literary P signed a different formal predecessor")
        if any(candidate_inputs[path] != raw for path, raw in signed_candidates.items()):
            raise PipelineError("M2 successor literary P signed different candidate bytes")
    doc.update(producer_receipt_id=producer["receipt_id"], review_receipt_id=review["receipt_id"],
        adjudication_receipt_id=adjudication["receipt_id"], dossier_path=producer["output_path"],
        captured_at=captured_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat())
    with tempfile.TemporaryDirectory(prefix="m2-v2-transaction-", dir=candidate_root) as name:
        snapshot_path = Path(name) / "snapshot.json"
        write_json(snapshot_path, doc)
        snapshot = validate_m2_nomenclature_snapshot(report, critical, snapshot_path=snapshot_path, receipt_path=candidate_registry)
        if not snapshot["complete"]:
            raise PipelineError("M2 v2 transaction snapshot invalid: " + "; ".join(snapshot["errors"]))
        gate["editorial_decisions"]["chinese_nomenclature_research_completed"] = True
        gate["artifact_locks"]["chinese_nomenclature_research_completed"] = [
            {"path": M2_NOMENCLATURE_SNAPSHOT_PATH.relative_to(ROOT).as_posix(), "sha256": sha256_bytes(snapshot_path.read_bytes())}, prior]
        payloads = {NOMENCLATURE_DIR / f"{table}.tsv": (candidate_nom / f"{table}.tsv").read_bytes() for table in NOMENCLATURE_TABLE_SCHEMAS}
        payloads.update({NOMENCLATURE_MANIFEST_PATH: (candidate_nom / "manifest.json").read_bytes(),
            RESEARCH_SOURCES_PATH: candidate_sources.read_bytes(), TASK_RECEIPTS_PATH: candidate_registry.read_bytes(),
            M2_NOMENCLATURE_SNAPSHOT_PATH: snapshot_path.read_bytes(),
            GATE_PATH: (json.dumps(gate, ensure_ascii=False, indent=2) + "\n").encode("utf-8")})
        if accepted_successor:
            stale_controls = _m3_successor_control_payloads(originals)
            successor_gate = json.loads(stale_controls[GATE_PATH])
            successor_gate["artifact_locks"]["chinese_nomenclature_research_completed"] = gate["artifact_locks"]["chinese_nomenclature_research_completed"]
            stale_controls[GATE_PATH] = (json.dumps(successor_gate, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
            payloads.update(stale_controls)
            name_path = NOMENCLATURE_DIR / "name-analysis.tsv"
            parse_names = lambda path: _read_exact_tsv_rows(path, NOMENCLATURE_TABLE_SCHEMAS["name-analysis"], label="M2 successor NAME")
            spliced = _m2_successor_name_splice(
                parse_names(name_path), _m2_external_name_witness(snapshot_path=M2_NOMENCLATURE_SNAPSHOT_PATH,
                    receipts=validate_task_receipts()), parse_names(candidate_nom / "name-analysis.tsv"))
            payloads[name_path] = _tsv_rows_text(NOMENCLATURE_TABLE_SCHEMAS["name-analysis"], spliced).encode("utf-8")
        for path, expected in {**originals, **candidate_inputs}.items():
            if path.read_bytes() != expected:
                raise PipelineError(f"M2 transaction input changed during preflight: {path}")
        if dry_run:
            return {**report, "dry_run": True, "formal_acceptance": False, "formal_write_count": len(payloads), "snapshot_complete": True}
        def verify() -> None:
            current = validate_nomenclature(corpus, critical, _chinese_only=True)
            snap = validate_m2_nomenclature_snapshot(current, critical)
            after_gate = load_json(GATE_PATH)
            after_decisions = validate_editorial_decisions(after_gate)
            after_locks = validate_gate_artifact_locks(after_gate, after_decisions)
            if not current["valid"] or current["chinese_projection_sha256"] != report["chinese_projection_sha256"] or not snap["complete"] or not after_locks["verified"]["chinese_nomenclature_research_completed"] or not after_locks["verified"]["full_text_alignment_completed"]:
                raise PipelineError("M2 v2 formal transaction verification failed")
        _atomic_replace_file_set(payloads, verify=verify)
    return {**report, "dry_run": False, "formal_acceptance": True, "snapshot_complete": True}



def _is_english_script_form(value: str) -> bool:
    has_latin_letter = bool(
        re.search(r"[A-Za-z\u00C0-\u024F\u1E00-\u1EFF]", value)
    )
    has_cjk_script = bool(
        re.search(
            r"[\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF"
            r"\u3040-\u30FF\uAC00-\uD7AF]",
            value,
        )
    )
    return has_latin_letter and not has_cjk_script


def _is_supported_numeric_title_name(
    value: str, item: dict[str, str] | None
) -> bool:
    if item is None or item.get("kind") != "title":
        return False
    zh_form = item.get("zh_form", "")
    return (
        isinstance(zh_form, str)
        and re.fullmatch(r"[0-9]+", zh_form) is not None
        and value == zh_form
    )


@_with_nomenclature_receipt_context
def validate_nomenclature(
    corpus: Corpus,
    critical_sha256: str,
    *,
    required_seed_forms: set[str] | None = None,
    nomenclature_dir: Path | None = None,
    manifest_path: Path | None = None,
    research_sources_path: Path | None = None,
    receipt_path: Path | None = None,
    coverage_path: Path | None = None,
    termbase_dir: Path | None = None,
    m2_seed_path: Path | None = None,
    m2_snapshot_path: Path | None = None,
    _chinese_only: bool = False,
    _m2_successor_candidate: bool = False,
) -> dict[str, Any]:
    """Validate Chinese provenance research separately from English naming."""
    effective_nomenclature_dir = nomenclature_dir or NOMENCLATURE_DIR
    effective_manifest_path = manifest_path or (
        effective_nomenclature_dir / "manifest.json"
    )
    effective_research_sources_path = research_sources_path or RESEARCH_SOURCES_PATH
    effective_coverage_path = coverage_path or (
        effective_nomenclature_dir / "n0-inventory-coverage.tsv"
    )
    effective_termbase_dir = termbase_dir or TERMBASE_DIR
    effective_m2_seed_path = m2_seed_path or M2_SEED_OBLIGATIONS_PATH
    effective_m2_snapshot_path = m2_snapshot_path or M2_NOMENCLATURE_SNAPSHOT_PATH
    errors: list[str] = []
    warnings: list[str] = []
    project_row_receipts: list[tuple[str, str, str]] = []
    receipts = validate_task_receipts(receipt_path)
    if not receipts["valid"]:
        errors.extend(
            f"Codex task receipts: {message}" for message in receipts["errors"]
        )

    manifest = load_json(effective_manifest_path)
    external_route = _m2_external_route(manifest)
    if external_route and _chinese_only:
        # This is the Chinese view used after later English-only promotion.
        # The original on-disk manifest and every English artifact stay unchanged.
        manifest = {**manifest, "english_naming_complete": False}
    allowed_manifest_keys = {
        "schema_version",
        "source_layer",
        "source_critical_sha256",
        "inventory_frozen",
        "chinese_research_complete",
        "english_naming_complete",
        "external_novel_translations",
        "notes",
    }
    if external_route:
        allowed_manifest_keys |= {"acceptance_profile", "screening_evidence"}
    if set(manifest) != allowed_manifest_keys:
        errors.append(
            "data/nomenclature/manifest.json: keys mismatch; "
            f"missing={sorted(allowed_manifest_keys - set(manifest))}, "
            f"unknown={sorted(set(manifest) - allowed_manifest_keys)}"
        )
    if manifest.get("schema_version") != 1 and not external_route:
        errors.append("data/nomenclature/manifest.json: unsupported version/profile")
    if manifest.get("source_layer") != "zh-critical":
        errors.append("data/nomenclature/manifest.json: source_layer must be zh-critical")
    for field_name in (
        "inventory_frozen",
        "chinese_research_complete",
        "english_naming_complete",
    ):
        if not isinstance(manifest.get(field_name), bool):
            errors.append(
                f"data/nomenclature/manifest.json: {field_name} must be boolean"
            )
    if manifest.get("external_novel_translations") != "excluded":
        errors.append(
            "data/nomenclature/manifest.json: external_novel_translations must remain excluded"
        )
    locked_hash = manifest.get("source_critical_sha256")
    if locked_hash is not None and (
        not isinstance(locked_hash, str)
        or not re.fullmatch(r"[A-F0-9]{64}", locked_hash)
    ):
        errors.append(
            "data/nomenclature/manifest.json: source_critical_sha256 must be null or SHA-256"
        )
    if manifest.get("inventory_frozen") and locked_hash != critical_sha256:
        errors.append(
            "data/nomenclature/manifest.json: frozen inventory is not bound to the current critical text"
        )
    if manifest.get("chinese_research_complete") and not manifest.get(
        "inventory_frozen"
    ):
        errors.append(
            "data/nomenclature/manifest.json: Chinese research cannot complete before inventory freeze"
        )
    if manifest.get("english_naming_complete") and not manifest.get(
        "chinese_research_complete"
    ):
        errors.append(
            "data/nomenclature/manifest.json: English naming cannot complete before Chinese research"
        )

    tables = {
        name: _load_nomenclature_table(
            name, errors, nomenclature_dir=effective_nomenclature_dir
        )
        for name in NOMENCLATURE_TABLE_SCHEMAS
    }
    successor_english_preserved = False
    if _m2_successor_candidate:
        if not external_route or not _chinese_only:
            errors.append("M2 successor candidate permission is Chinese-only v2 validation")
        else:
            try:
                _m2_successor_candidate_english(
                    effective_nomenclature_dir, tables, effective_m2_snapshot_path,
                )
                successor_english_preserved = True
            except (PipelineError, OSError, ValueError, KeyError, TypeError) as exc:
                errors.append(f"M2 successor preserved English: {exc}")
    v2_english_history = False
    if external_route:
        history_hashes = M2_EXTERNAL_ENGLISH_HISTORY_HASHES
        for name in ("english-precedents", "rendering-candidates"):
            rows = tables[name]
            if rows and sha256_bytes((effective_nomenclature_dir / f"{name}.tsv").read_bytes()) != history_hashes[name]:
                if not successor_english_preserved and not _m2_external_english_permission(effective_m2_snapshot_path, receipt_path):
                    errors.append("M2 v2 forbids new English candidates before formal M1/M2 acceptance")
        english_names = [{field: row[field] for field in ("name_analysis_id", "pinyin_form", "recommended_strategy")} for row in tables["name-analysis"] if row["pinyin_form"] or row["recommended_strategy"]]
        if english_names and canonical_payload_sha256(english_names) != history_hashes["name-analysis-english"]:
            if not successor_english_preserved and not _m2_external_english_permission(effective_m2_snapshot_path, receipt_path):
                errors.append("M2 v2 forbids new English name-analysis candidates")
        v2_english_history = _chinese_only or not _m2_external_english_permission(effective_m2_snapshot_path, receipt_path)
        if v2_english_history:
            tables["english-precedents"] = []
            tables["rendering-candidates"] = []
            tables["dossiers"] = [row for row in tables["dossiers"] if row["stage"] != "M3"]
    m2_name_view = tables["name-analysis"]
    if external_route:
        try:
            if not successor_english_preserved:
                m2_name_view = _m2_external_accepted_name_view(
                    tables["name-analysis"], snapshot_path=effective_m2_snapshot_path,
                    receipts=receipts,
                )
        except (PipelineError, OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(f"M2 accepted NAME view: {exc}")
        if _chinese_only:
            tables["name-analysis"] = m2_name_view
    early_english_name_analysis = any(
        row["status"] == "approved"
        or bool(row["pinyin_form"].strip())
        or bool(row["recommended_strategy"].strip())
        for row in tables["name-analysis"]
    )
    early_english_item_status = any(
        row["research_status"]
        in {"en-researching", "en-reviewed", "rendering-review", "approved"}
        for row in tables["items"]
    )
    if v2_english_history:
        early_english_name_analysis = early_english_item_status = False
    try:
        prior_m2_snapshot_status = load_json(effective_m2_snapshot_path).get("status")
    except PipelineError:
        prior_m2_snapshot_status = None
    historical_english_rows_after_reopen = _canonical_m2_snapshot_is_reopened(
        nomenclature_dir=effective_nomenclature_dir,
        snapshot_path=effective_m2_snapshot_path,
        snapshot_status=prior_m2_snapshot_status,
    )
    if (
        tables["english-precedents"]
        or tables["rendering-candidates"]
        or early_english_name_analysis
        or early_english_item_status
    ) and not manifest.get("chinese_research_complete"):
        if historical_english_rows_after_reopen:
            warnings.append(M2_REOPENED_ENGLISH_HISTORY_WARNING)
        else:
            errors.append(
                "N2-N4 English naming rows are forbidden; N2-N4 item states are forbidden and name-analysis decisions are forbidden until the complete N0-N1 Chinese stage is declared complete"
            )
    item_owners = _unique_nomenclature_ids(
        tables["items"],
        table_name="items",
        id_field="item_id",
        pattern=r"NOM-[0-9]{6}",
        errors=errors,
    )
    origin_owners = _unique_nomenclature_ids(
        tables["chinese-origins"],
        table_name="chinese-origins",
        id_field="claim_id",
        pattern=r"ZHOR-[0-9]{6}",
        errors=errors,
    )
    form_owners = _unique_nomenclature_ids(
        tables["forms"],
        table_name="forms",
        id_field="form_id",
        pattern=r"FORM-[0-9]{6}",
        errors=errors,
    )
    precedent_owners = _unique_nomenclature_ids(
        tables["english-precedents"],
        table_name="english-precedents",
        id_field="precedent_id",
        pattern=r"ENPR-[0-9]{6}",
        errors=errors,
    )
    rendering_owners = _unique_nomenclature_ids(
        tables["rendering-candidates"],
        table_name="rendering-candidates",
        id_field="rendering_id",
        pattern=r"REND-[0-9]{6}",
        errors=errors,
    )
    name_analysis_owners = _unique_nomenclature_ids(
        tables["name-analysis"],
        table_name="name-analysis",
        id_field="name_analysis_id",
        pattern=r"NAME-[0-9]{6}",
        errors=errors,
    )
    del origin_owners, precedent_owners, rendering_owners, name_analysis_owners
    external_screening = None
    if external_route:
        screening_anchors = {p.paragraph_id: p.zh_critical for p in [*corpus.paratext_paragraphs, *corpus.paragraphs]}
        screening_anchors.update({f"{v.volume_id}#heading": v.heading_critical for v in corpus.volumes})
        screening_anchors.update({f"{u.source_unit_id}#heading": u.heading_critical for u in corpus.units})
        external_screening = validate_m2_external_screening(manifest, critical_sha256,
            item_owners=item_owners, tables={**tables, "name-analysis": m2_name_view}, context_anchors=screening_anchors,
            research_sources_path=effective_research_sources_path, receipts=receipts)
        errors.extend(external_screening["errors"])
        inherited_item_ids = set(external_screening["inherited_item_ids"])
        n1_required_item_ids = set(external_screening["required_item_ids"]) - inherited_item_ids
        all_m2_batches = m2_n1_research_batches(item_owners, tables["dossiers"])
        referenced_paths = set()
        for group in external_screening["groups"]:
            direct = {ref["path"] for ref in group["evidence"]}
            # Only a successfully validated inner chain can classify attachments.
            # Per-group subtraction retains any direct use in a different group.
            if group["group_id"] in external_screening["inherited_group_ids"]:
                chain = group["inherited_chain"]
                direct -= {entry["artifact"]["path"] for entry in chain.get("attachments", [])}
                direct |= {chain[role]["artifact"]["path"]
                           for role in ("producer", "counter_review", "adjudication")}
            referenced_paths.update(direct)
        referenced_m2_batches = {
            row["research_batch_id"] for row in tables["dossiers"] if row["stage"] == "M2" and (
                row["dossier_path"] in referenced_paths or any(
                    receipts["by_id"].get(row[field], {}).get("output_path") in referenced_paths
                    for field in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")))
        }
        relevant_m2_batches = [
            batch for batch in all_m2_batches
            if set(batch["item_ids"]) & n1_required_item_ids or batch["batch_id"] in referenced_m2_batches
        ]
        for row in tables["dossiers"]:
            if row["stage"] == "M2" and row["research_batch_id"] in referenced_m2_batches and row["status"] != "accepted":
                errors.append(f"{row['dossier_id']}: referenced historical M2 chain is not accepted")
        relevant_m2_batch_items = {
            item_id for batch in relevant_m2_batches for item_id in batch["item_ids"]
        }
        dossier_rows_for_validation = [
            row for row in tables["dossiers"]
            if row["stage"] != "M2" or row["item_id"] in relevant_m2_batch_items
        ]
        external_screening["historical_m2_dossiers_not_adopted"] = [
            {key: row[key] for key in ("dossier_id", "item_id", "research_batch_id", "dossier_path", "status")}
            for row in tables["dossiers"] if row["stage"] == "M2" and row not in dossier_rows_for_validation
        ]
        required_claim_ids_v2 = {key for group in external_screening["groups"] for key in group["required_claim_ids"]}
        external_screening["historical_claim_receipts_not_revalidated"] = [
            row["claim_id"] for row in tables["chinese-origins"] if row["claim_id"] not in required_claim_ids_v2
        ]
    else:
        inherited_item_ids = set()
        n1_required_item_ids = set()
        relevant_m2_batches = m2_n1_research_batches(item_owners, tables["dossiers"])
        relevant_m2_batch_items = {
            item_id for batch in relevant_m2_batches for item_id in batch["item_ids"]
        }
        dossier_rows_for_validation = tables["dossiers"]
    dossier_owners = _unique_nomenclature_ids(
        dossier_rows_for_validation,
        table_name="dossiers",
        id_field="dossier_id",
        pattern=r"DOS-[0-9]{6}",
        errors=errors,
    )

    accepted_chinese_dossiers: Counter[str] = Counter()
    accepted_english_dossiers: Counter[str] = Counter()
    accepted_m2_membership: dict[str, dict[str, str]] = {}
    accepted_m3_membership: dict[str, dict[str, str]] = {}
    accepted_promotion_representations: dict[str, dict[str, Any]] = {}
    accepted_pinyin_source_routes: dict[str, dict[str, Any]] = {}
    dossier_no_upstream_items: set[str] = set()
    active_dossier_keys: set[tuple[str, str]] = set()
    m2_rows_by_item: dict[str, dict[str, str]] = {}
    m3_rows_by_item: dict[str, dict[str, str]] = {}
    for item_id, membership in (
        external_screening["inherited_membership"].items() if external_route else ()
    ):
        accepted_chinese_dossiers[item_id] = 1
        accepted_m2_membership[item_id] = {
            "inherited": True,
            "group_id": membership["group_id"],
            "producer_receipt_id": "",
            "review_receipt_id": "",
            "adjudication_receipt_id": "",
            "claim_ids": membership["claim_ids"],
            "name_analysis_ids": membership["name_analysis_ids"],
            "producer_task_id": membership["producer_task_id"],
            "counter_review_task_id": membership["counter_review_task_id"],
            "producer_output_path": membership["producer_output_path"],
            "counter_review_output_path": membership["counter_review_output_path"],
            "producer_output_sha256": membership["producer_output_sha256"],
            "counter_review_output_sha256": membership["counter_review_output_sha256"],
        }
    for row in dossier_owners.values():
        prefix = f"data/nomenclature/dossiers.tsv:{row['_line_number']}"
        item_id = row["item_id"]
        stage = row["stage"]
        status = row["status"]
        if item_id not in item_owners:
            errors.append(f"{prefix}: unknown item_id {item_id!r}")
        if stage not in {"M2", "M3"}:
            errors.append(f"{prefix}: stage must be M2 or M3")
        if stage == "M2" and not re.fullmatch(
            r"M2-N1-[A-Z0-9][A-Z0-9-]{0,63}", row["research_batch_id"]
        ):
            errors.append(f"{prefix}: M2 dossier requires a stable package ID")
        if stage == "M3" and not re.fullmatch(
            r"M3-N2N4-[A-Z0-9][A-Z0-9-]{0,63}", row["research_batch_id"]
        ):
            errors.append(f"{prefix}: M3 dossier requires a stable package ID")
        if status not in {"accepted", "rework-required", "unresolved", "superseded"}:
            errors.append(f"{prefix}: invalid dossier status {status!r}")
        if status != "superseded":
            dossier_key = (item_id, stage)
            if dossier_key in active_dossier_keys:
                errors.append(f"{prefix}: duplicate active item/stage dossier")
            active_dossier_keys.add(dossier_key)
        if stage == "M2" and status != "superseded":
            m2_rows_by_item[item_id] = row
        if stage == "M3" and status != "superseded":
            m3_rows_by_item[item_id] = row

    active_item_ids = {
        item_id
        for item_id, row in item_owners.items()
        if row["research_status"] != "deprecated"
    }
    if manifest.get("chinese_research_complete"):
        dossier_required = n1_required_item_ids if external_route else active_item_ids
        missing = sorted(dossier_required - set(m2_rows_by_item))
        extra = [] if external_route else sorted(set(m2_rows_by_item) - active_item_ids)
        if missing or extra:
            errors.append(
                ("M2 v2 selected research dossiers must cover each non-inherited required item; "
                 if external_route else "M2 active dossiers must cover the active item set exactly once; ")
                +
                f"missing={missing}, extra={extra}"
            )
    if manifest.get("english_naming_complete"):
        missing = sorted(active_item_ids - set(m3_rows_by_item))
        extra = sorted(set(m3_rows_by_item) - active_item_ids)
        if missing or extra:
            errors.append(
                "M3 active dossiers must cover the active item set exactly once; "
                f"missing={missing}, extra={extra}"
            )

    for batch in relevant_m2_batches:
        batch_id = batch["batch_id"]
        item_ids = list(batch["item_ids"])
        rows_for_batch = [m2_rows_by_item[item_id] for item_id in item_ids]
        if any(row["research_batch_id"] != batch_id for row in rows_for_batch):
            errors.append(f"{batch_id}: research_batch_id does not match declared package membership")
            continue
        governance = {
            (
                row["producer_receipt_id"].strip(),
                row["review_receipt_id"].strip(),
                row["adjudication_receipt_id"].strip(),
                row["dossier_path"].strip(),
                row["status"],
            )
            for row in rows_for_batch
        }
        if len(governance) != 1:
            errors.append(f"{batch_id}: all members must share one chain and disposition")
            continue
        producer_id, review_id, adjudication_id, dossier_path, status = next(iter(governance))
        subject_sha256 = m2_n1_batch_subject_sha256(
            item_ids, item_owners=item_owners, tables=tables
        )
        chain_errors = validate_receipt_chain(
            receipts,
            producer_receipt_id=producer_id,
            review_receipt_id=review_id,
            adjudication_receipt_id=adjudication_id,
            stage="M2",
            scope_id=batch_id,
            dossier_path=dossier_path,
            adjudication_status=status,
            subject_sha256=subject_sha256,
        )
        errors.extend(f"{batch_id}: {message}" for message in chain_errors)
        artifact_report = {"errors": [], "no_upstream_items": set()}
        if not chain_errors and status == "accepted":
            artifact_report = validate_m2_n1_batch_artifacts(
                batch=batch,
                item_owners=item_owners,
                tables=tables,
                receipts=receipts,
                producer_receipt_id=producer_id,
                review_receipt_id=review_id,
                adjudication_receipt_id=adjudication_id,
                dossier_path=dossier_path,
                subject_sha256=subject_sha256,
            )
            errors.extend(f"{batch_id}: {message}" for message in artifact_report["errors"])
        if not chain_errors and not artifact_report["errors"] and status == "accepted":
            dossier_no_upstream_items.update(artifact_report["no_upstream_items"])
            for item_id in item_ids:
                if external_route and item_id in inherited_item_ids:
                    continue
                accepted_chinese_dossiers[item_id] += 1
                accepted_m2_membership[item_id] = {
                    "batch_id": batch_id,
                    "producer_receipt_id": producer_id,
                    "review_receipt_id": review_id,
                    "adjudication_receipt_id": adjudication_id,
                }
    known_units = {
        "PT-000001",
        *(volume.volume_id for volume in corpus.volumes),
        *(unit.source_unit_id for unit in corpus.units),
    }
    paragraphs_by_unit: defaultdict[str, list[str]] = defaultdict(list)
    for paragraph in corpus.paragraphs:
        paragraphs_by_unit[paragraph.source_unit_id].append(paragraph.zh_critical)
    unit_text = {
        unit.source_unit_id: "\n".join(
            [unit.heading_critical, *paragraphs_by_unit[unit.source_unit_id]]
        )
        for unit in corpus.units
    }
    unit_text["PT-000001"] = "\n".join(
        paragraph.zh_critical for paragraph in corpus.paratext_paragraphs
    )
    unit_text.update(
        {volume.volume_id: volume.heading_critical for volume in corpus.volumes}
    )
    context_anchors: dict[str, str] = {
        paragraph.paragraph_id: paragraph.zh_critical
        for paragraph in [*corpus.paratext_paragraphs, *corpus.paragraphs]
    }
    context_anchors.update(
        {f"{volume.volume_id}#heading": volume.heading_critical for volume in corpus.volumes}
    )
    context_anchors.update(
        {f"{unit.source_unit_id}#heading": unit.heading_critical for unit in corpus.units}
    )
    seed_obligations: list[dict[str, Any]] = []
    known_canonical_owner_ids: set[str] = set()
    seed_table_names = (
        ("entities", "terms")
        if external_route and v2_english_history
        else TERMBASE_TABLE_SCHEMAS
    )
    loaded_seed_tables = {
        table_name: _load_termbase_table(
            effective_termbase_dir, table_name, errors
        )
        for table_name in seed_table_names
    }
    entity_categories = {
        row["entity_id"]: row["category"]
        for row in loaded_seed_tables["entities"]
    }
    term_categories = {
        row["term_id"]: row["category"]
        for row in loaded_seed_tables["terms"]
    }
    known_canonical_owner_ids.update(entity_categories)
    known_canonical_owner_ids.update(term_categories)
    canonical_owner_categories = {**entity_categories, **term_categories}
    if required_seed_forms is None and not external_route:
        seed_obligations.extend(
            _load_m2_seed_obligations(effective_m2_seed_path, errors)
        )
    elif required_seed_forms is not None:
        seed_obligations.extend(
            {
                "obligation_id": f"TEST-SEED-{index:04d}",
                "zh_form": value,
                "allowed_kinds": set(NOMENCLATURE_ITEM_KINDS),
                "allowed_depths": {"A", "B", "C", "D"},
                "canonical_owner_id": None,
            }
            for index, value in enumerate(sorted(required_seed_forms), start=1)
        )

    research_source_metadata: dict[str, dict[str, str]] = {}
    source_path = effective_research_sources_path
    try:
        with source_path.open("r", encoding="utf-8", newline="") as handle:
            raw_source_rows = list(csv.reader(handle, delimiter="\t"))
        if not raw_source_rows or tuple(raw_source_rows[0]) != RESEARCH_SOURCE_HEADER:
            errors.append(
                "data/research/sources.tsv: header does not match the research-source contract"
            )
        else:
            for line_number, values in enumerate(raw_source_rows[1:], start=2):
                prefix = f"data/research/sources.tsv:{line_number}"
                if len(values) != len(RESEARCH_SOURCE_HEADER):
                    errors.append(
                        f"{prefix}: expected {len(RESEARCH_SOURCE_HEADER)} columns"
                    )
                    continue
                source_row = dict(zip(RESEARCH_SOURCE_HEADER, values, strict=True))
                source_id = source_row["source_id"]
                if not re.fullmatch(r"SRC-[A-Z0-9-]+", source_id):
                    errors.append(f"{prefix}: invalid source_id {source_id!r}")
                elif source_id in research_source_metadata:
                    errors.append(f"{prefix}: duplicate source_id {source_id}")
                else:
                    research_source_metadata[source_id] = source_row
                if source_row["tier"] not in RESEARCH_SOURCE_TIERS:
                    errors.append(f"{prefix}: invalid tier {source_row['tier']!r}")
                if not re.fullmatch(
                    r"(?:zh|en|sa|pi|und|multilingual)(?:-[A-Za-z0-9]+)*",
                    source_row["language"],
                ):
                    errors.append(
                        f"{prefix}: invalid language {source_row['language']!r}"
                    )
                if source_row["source_kind"] not in RESEARCH_SOURCE_KINDS:
                    errors.append(
                        f"{prefix}: invalid source_kind {source_row['source_kind']!r}"
                    )
                if source_row["authority_level"] not in RESEARCH_SOURCE_AUTHORITIES:
                    errors.append(
                        f"{prefix}: invalid authority_level {source_row['authority_level']!r}"
                    )
                tier_contracts = {
                    "project-authority": (
                        {"local-corpus"},
                        {"project-only"},
                    ),
                    "provenance-only": (
                        {"project-record"},
                        {"project-only"},
                    ),
                    "integrity-control": (
                        {"project-record"},
                        {"project-only"},
                    ),
                    "primary-source": (
                        {"classical-text", "scripture-edition", "critical-edition"},
                        {"primary"},
                    ),
                    "authoritative-reference": (
                        {"dictionary", "critical-edition", "institutional-reference"},
                        {"scholarly", "institutional"},
                    ),
                    "peer-reviewed-research": (
                        {"journal-article"},
                        {"scholarly"},
                    ),
                    "scholarly-monograph": (
                        {"monograph"},
                        {"scholarly"},
                    ),
                    "institutional-terminology": (
                        {"terminology-database", "institutional-reference"},
                        {"institutional"},
                    ),
                }
                tier_contract = tier_contracts.get(source_row["tier"])
                if tier_contract and (
                    source_row["source_kind"] not in tier_contract[0]
                    or source_row["authority_level"] not in tier_contract[1]
                ):
                    errors.append(
                        f"{prefix}: tier/source_kind/authority_level combination is invalid"
                    )
                for field_name in (
                    "title",
                    "publisher_or_owner",
                    "locator",
                    "accessed_at",
                    "allowed_use",
                ):
                    if not source_row[field_name].strip():
                        errors.append(f"{prefix}: {field_name} is required")
                if source_row["accessed_at"]:
                    try:
                        datetime.strptime(source_row["accessed_at"], "%Y-%m-%d")
                    except ValueError:
                        errors.append(f"{prefix}: accessed_at must be YYYY-MM-DD")
    except FileNotFoundError:
        errors.append("data/research/sources.tsv is missing")
    known_research_sources = set(research_source_metadata)

    m3_validation_batches = m3_n2n4_batches(item_owners, tables["dossiers"])
    m3_m2_reuse_scope = object()
    m3_m2_reuse: tuple[M3M2AcceptanceReuseProof, object] | None = None
    if (
        external_route
        and not _chinese_only
        and m3_validation_batches
        and any(row["status"] == "accepted" for row in m3_rows_by_item.values())
        and not errors
    ):
        code_paths = (
            Path(__file__),
            Path(_pipeline_governance.__file__),
            Path(_m2_recall_projection.__file__),
            Path(__file__).with_name("m2_recovery_successor.py"),
        )
        snapshot_before = m3_m2_snapshot_binding(effective_m2_snapshot_path)
        code_before = m3_m2_reuse_code_sha256s(code_paths)
        guard_reads = M3M2GuardReadSet()
        try:
            with guard_reads:
                guard_report = require_m2_external_acceptance_for_m3(
                    effective_m2_snapshot_path
                )
            snapshot_after = m3_m2_snapshot_binding(effective_m2_snapshot_path)
            code_after = m3_m2_reuse_code_sha256s(code_paths)
            dependency_signatures = guard_reads.freeze()
            if snapshot_after != snapshot_before:
                raise M3M2AcceptanceReuseError("M2 snapshot changed during current validation")
            if code_after != code_before:
                raise M3M2AcceptanceReuseError("M3 guard or validation code changed during current validation")
            if not guard_report.get("valid") or not guard_report.get("chinese_research_complete"):
                raise M3M2AcceptanceReuseError("the current M2 guard did not return a complete valid report")
            if (
                critical_sha256 != snapshot_after[3]
                or guard_report.get("chinese_projection_sha256") != snapshot_after[2]
            ):
                raise M3M2AcceptanceReuseError("the current guard, critical text, and M2 snapshot disagree")
            m3_m2_reuse = (
                M3M2AcceptanceReuseProof(
                    snapshot_path=snapshot_after[0],
                    snapshot_sha256=snapshot_after[1],
                    chinese_projection_sha256=snapshot_after[2],
                    source_critical_sha256=snapshot_after[3],
                    current_critical_sha256=critical_sha256,
                    dependency_signatures=dependency_signatures,
                    code_sha256s=code_after,
                    scope=m3_m2_reuse_scope,
                    _seal=_M3_M2_REUSE_PROOF_SEAL,
                ),
                m3_m2_reuse_scope,
            )
        except M3M2AcceptanceReuseError as exc:
            raise PipelineError(f"M3 current M2 validation cannot be reused: {exc}") from exc

    for batch in m3_n2n4_batches(item_owners, tables["dossiers"]):
        batch_id = batch["batch_id"]
        item_ids = list(batch["item_ids"])
        rows_for_batch = [m3_rows_by_item[item_id] for item_id in item_ids]
        if any(row["research_batch_id"] != batch_id for row in rows_for_batch):
            errors.append(
                f"{batch_id}: research_batch_id does not match declared M3 package membership"
            )
            continue
        governance = {
            (
                row["producer_receipt_id"].strip(),
                row["review_receipt_id"].strip(),
                row["adjudication_receipt_id"].strip(),
                row["dossier_path"].strip(),
                row["status"],
            )
            for row in rows_for_batch
        }
        if len(governance) != 1:
            errors.append(f"{batch_id}: all M3 members must share one chain and disposition")
            continue
        producer_id, review_id, adjudication_id, dossier_path, status = next(
            iter(governance)
        )
        subject_sha256 = m3_n2n4_batch_subject_sha256(
            item_ids,
            item_owners=item_owners,
            tables=tables,
            research_source_metadata=research_source_metadata,
            termbase_tables=loaded_seed_tables,
        )
        chain_errors = validate_receipt_chain(
            receipts,
            producer_receipt_id=producer_id,
            review_receipt_id=review_id,
            adjudication_receipt_id=adjudication_id,
            stage="M3",
            scope_id=batch_id,
            dossier_path=dossier_path,
            adjudication_status=status,
            subject_sha256=subject_sha256,
        )
        errors.extend(f"{batch_id}: {message}" for message in chain_errors)
        artifact_report = {"errors": [], "warnings": []}
        if not chain_errors and status == "accepted":
            try:
                artifact_report = validate_m3_n2n4_batch_artifacts(
                    batch=batch,
                    item_owners=item_owners,
                    tables=tables,
                    research_source_metadata=research_source_metadata,
                    termbase_tables=loaded_seed_tables,
                    receipts=receipts,
                    producer_receipt_id=producer_id,
                    review_receipt_id=review_id,
                    adjudication_receipt_id=adjudication_id,
                    dossier_path=dossier_path,
                    subject_sha256=subject_sha256,
                    m2_snapshot_path=effective_m2_snapshot_path,
                    receipt_path=receipt_path,
                    _m2_acceptance_reuse=m3_m2_reuse,
                    _current_critical_sha256=critical_sha256,
                )
            except PipelineError as exc:
                artifact_report = {"errors": [str(exc)], "warnings": []}
            errors.extend(
                f"{batch_id}: {message}" for message in artifact_report["errors"]
            )
            warnings.extend(
                f"{batch_id}: {message}"
                for message in artifact_report.get("warnings", [])
            )
        if not chain_errors and not artifact_report["errors"] and status == "accepted":
            for item_id in item_ids:
                accepted_english_dossiers[item_id] += 1
                accepted_m3_membership[item_id] = {
                    "batch_id": batch_id,
                    "producer_receipt_id": producer_id,
                    "review_receipt_id": review_id,
                    "adjudication_receipt_id": adjudication_id,
                }
                declaration = artifact_report.get("promotion_representations", {}).get(item_id)
                pinyin_route = artifact_report.get("pinyin_source_routes", {}).get(item_id)
                if pinyin_route is not None:
                    accepted_pinyin_source_routes[item_id] = pinyin_route
                if declaration is not None:
                    accepted_promotion_representations[item_id] = {
                        **accepted_m3_membership[item_id],
                        "producer_output_sha256": receipts["by_id"][producer_id]["output_sha256"],
                        "dossier_path": dossier_path,
                        "item_subject_sha256": nomenclature_item_subject_sha256(
                            item_id, "M3", item_owners=item_owners, tables=tables,
                            research_source_metadata=research_source_metadata,
                            termbase_tables=loaded_seed_tables,
                        ),
                        "promotion_representation": declaration,
                    }

    alignment_issue_metadata: dict[str, dict[str, str]] = {}
    alignment_issue_links: set[tuple[str, str, str]] = set()
    try:
        with (ROOT / "data" / "editorial" / "issues.tsv").open(
            "r", encoding="utf-8", newline=""
        ) as handle:
            alignment_issue_metadata = {
                row["issue_id"]: row
                for row in csv.DictReader(handle, delimiter="\t")
                if row.get("issue_id")
            }
    except FileNotFoundError:
        errors.append("data/editorial/issues.tsv is missing")
    try:
        with ISSUE_SCOPES_PATH.open("r", encoding="utf-8", newline="") as handle:
            issue_scope_rows = list(csv.DictReader(handle, delimiter="\t"))
        alignment_issue_links = {
            (row.get("issue_id", ""), row.get("scope_id", ""), row.get("relation", ""))
            for row in issue_scope_rows
        }
    except FileNotFoundError:
        errors.append("data/editorial/issue-scopes.tsv is missing")

    def validate_alignment_issue_binding(
        row: dict[str, str], *, prefix: str
    ) -> None:
        source_status = row["source_status"]
        issue_ids = [
            value.strip()
            for value in row.get("alignment_issue_ids", "").split(";")
            if value.strip()
        ]
        if len(issue_ids) != len(set(issue_ids)):
            errors.append(f"{prefix}: duplicate alignment_issue_ids")
        if source_status == "clean" and issue_ids:
            errors.append(f"{prefix}: clean source status must not cite alignment issues")
        if source_status in {"source-question", "resolved", "unresolvable-source"}:
            if not issue_ids:
                errors.append(f"{prefix}: {source_status} requires alignment_issue_ids")
            if not row.get("notes", "").strip():
                errors.append(f"{prefix}: {source_status} requires an explanatory note")
        for issue_id in issue_ids:
            if issue_id not in alignment_issue_metadata:
                errors.append(f"{prefix}: unknown alignment issue {issue_id!r}")
            scope_id = row.get("first_source_unit", "")
            allowed_relations = (
                {"unresolved-source-condition"}
                if source_status in {"source-question", "unresolvable-source"}
                else {"repair-applied", "review-context"}
            )
            if not any(
                (issue_id, scope_id, relation) in alignment_issue_links
                for relation in allowed_relations
            ):
                errors.append(
                    f"{prefix}: {issue_id} lacks a valid {source_status} link to {scope_id}"
                )

    for item_id, row in item_owners.items():
        prefix = f"data/nomenclature/items.tsv:{row['_line_number']}"
        if not row["zh_form"].strip():
            errors.append(f"{prefix}: zh_form is required")
        if row["kind"] not in NOMENCLATURE_ITEM_KINDS:
            errors.append(f"{prefix}: invalid kind {row['kind']!r}")
        if row["depth"] not in {"A", "B", "C", "D"}:
            errors.append(f"{prefix}: depth must be A, B, C, or D")
        if row["cultural_density"] not in {"low", "medium", "high"}:
            errors.append(f"{prefix}: invalid cultural_density")
        if row["recurrence_scope"] not in {
            "single",
            "chapter",
            "volume",
            "cross-volume",
            "whole-book",
        }:
            errors.append(f"{prefix}: invalid recurrence_scope")
        if row["mistranslation_risk"] not in {
            "low",
            "medium",
            "high",
            "critical",
        }:
            errors.append(f"{prefix}: invalid mistranslation_risk")
        if row["source_status"] not in NOMENCLATURE_SOURCE_STATUSES:
            errors.append(f"{prefix}: invalid source_status {row['source_status']!r}")
        else:
            validate_alignment_issue_binding(row, prefix=prefix)
        if row["research_status"] not in NOMENCLATURE_RESEARCH_STATUSES:
            errors.append(
                f"{prefix}: invalid research_status {row['research_status']!r}"
            )
        if row["canonical_owner_id"] and not re.fullmatch(
            r"(?:ENT|TERM)-[0-9]{4}", row["canonical_owner_id"]
        ):
            errors.append(f"{prefix}: invalid canonical_owner_id")
        elif (
            row["canonical_owner_id"]
            and known_canonical_owner_ids
            and row["canonical_owner_id"] not in known_canonical_owner_ids
        ):
            errors.append(
                f"{prefix}: unknown canonical_owner_id {row['canonical_owner_id']!r}"
            )
        elif row["canonical_owner_id"]:
            owner_category = canonical_owner_categories.get(row["canonical_owner_id"])
            allowed_owner_categories = NOMENCLATURE_KIND_TO_OWNER_CATEGORIES.get(
                row["kind"], set()
            )
            if owner_category not in allowed_owner_categories:
                errors.append(
                    f"{prefix}: item kind {row['kind']!r} is incompatible with "
                    f"canonical owner category {owner_category!r}"
                )
        if row["first_source_unit"] not in known_units:
            errors.append(
                f"{prefix}: unknown first_source_unit {row['first_source_unit']!r}"
            )
        elif row["zh_form"] and row["zh_form"] not in unit_text[
            row["first_source_unit"]
        ]:
            errors.append(
                f"{prefix}: zh_form is not attested in first_source_unit"
            )
        for field_name in ("context_anchor",):
            if not row[field_name].strip():
                errors.append(f"{prefix}: {field_name} is required")
        if row["context_anchor"]:
            anchor_text = context_anchors.get(row["context_anchor"])
            if anchor_text is None:
                errors.append(f"{prefix}: unknown context_anchor {row['context_anchor']!r}")
            elif row["zh_form"] not in anchor_text:
                errors.append(f"{prefix}: context_anchor does not attest zh_form")
        if row["source_status"] == "source-question" and row[
            "research_status"
        ] in NOMENCLATURE_ZH_COMPLETE_STATUSES - {"deprecated"}:
            errors.append(
                f"{prefix}: unresolved source-question blocks research promotion"
            )

    seen_item_forms: set[tuple[str, str]] = set()
    form_rows_by_item: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
    for row in form_owners.values():
        prefix = f"data/nomenclature/forms.tsv:{row['_line_number']}"
        item = item_owners.get(row["item_id"])
        if item is None:
            errors.append(f"{prefix}: unknown item_id {row['item_id']!r}")
        else:
            form_rows_by_item[row["item_id"]].append(row)
        key = (row["item_id"], row["zh_form"])
        if key in seen_item_forms:
            errors.append(f"{prefix}: duplicate Chinese surface for one item")
        seen_item_forms.add(key)
        if not row["zh_form"].strip():
            errors.append(f"{prefix}: zh_form is required")
        if row["relation_type"] not in NOMENCLATURE_FORM_RELATIONS:
            errors.append(
                f"{prefix}: invalid relation_type {row['relation_type']!r}"
            )
        if row["source_status"] not in NOMENCLATURE_SOURCE_STATUSES:
            errors.append(
                f"{prefix}: invalid source_status {row['source_status']!r}"
            )
        else:
            validate_alignment_issue_binding(row, prefix=prefix)
        if row["first_source_unit"] not in known_units:
            errors.append(
                f"{prefix}: unknown first_source_unit {row['first_source_unit']!r}"
            )
        elif row["zh_form"] and row["zh_form"] not in unit_text[
            row["first_source_unit"]
        ]:
            errors.append(f"{prefix}: zh_form is not attested in first_source_unit")
        anchor_text = context_anchors.get(row["context_anchor"])
        if anchor_text is None:
            errors.append(f"{prefix}: unknown context_anchor {row['context_anchor']!r}")
        elif row["zh_form"] not in anchor_text:
            errors.append(f"{prefix}: context_anchor does not attest zh_form")

    supported_origins: Counter[str] = Counter()
    supported_novel_usage: Counter[str] = Counter()
    supported_upstream_origins: Counter[str] = Counter()
    for row in tables["chinese-origins"]:
        prefix = f"data/nomenclature/chinese-origins.tsv:{row['_line_number']}"
        item = item_owners.get(row["item_id"])
        if item is None:
            errors.append(f"{prefix}: unknown item_id {row['item_id']!r}")
        if row["claim_type"] not in NOMENCLATURE_CLAIM_TYPES:
            errors.append(f"{prefix}: invalid claim_type {row['claim_type']!r}")
        if row["lineage"] not in NOMENCLATURE_ORIGIN_LINEAGES:
            errors.append(f"{prefix}: invalid lineage {row['lineage']!r}")
        if row["status"] not in NOMENCLATURE_ORIGIN_STATUSES:
            errors.append(f"{prefix}: invalid status {row['status']!r}")
        if row["status"] == "supported":
            supported_origins[row["item_id"]] += 1
            item_membership = accepted_m2_membership.get(row["item_id"])
            inherited_claim = bool(
                external_route
                and item_membership
                and item_membership.get("inherited")
                and row["claim_id"] in item_membership.get("claim_ids", [])
            )
            current_claim_receipt = not external_route or row["claim_id"] in required_claim_ids_v2
            for field_name in (
                "claim_text",
                "source_id",
                "locator",
                "evidence_excerpt_or_fact",
                "accessed_at",
                *(() if inherited_claim or not current_claim_receipt else ("evidence_receipt_id",)),
            ):
                if not row[field_name].strip():
                    errors.append(f"{prefix}: supported claim requires {field_name}")
            if inherited_claim:
                if row["evidence_receipt_id"].strip() and not _m2_inherited_receipt_matches(
                    receipts, row["evidence_receipt_id"].strip(), item_membership, role="producer"
                ):
                    errors.append(f"{prefix}: evidence receipt is not the inherited producer output")
            elif (external_route and current_claim_receipt
                  and receipts["by_id"].get(row["evidence_receipt_id"].strip(), {}).get("scope_id") == "PROJECT"):
                selected_groups = [group for group in external_screening["groups"]
                                   if row["claim_id"] in group["required_claim_ids"]]
                if (len(selected_groups) != 1 or not selected_groups[0]["input_ids"]
                        or selected_groups[0]["mode"] not in {"reuse", "new-research"}
                        or row["item_id"] not in selected_groups[0]["item_ids"]):
                    errors.append(f"{prefix}: PROJECT claim lacks exact selected item/input group")
                for message in validate_task_receipt_role(
                    receipts, receipt_id=row["evidence_receipt_id"].strip(),
                    role="producer", stage="M2", scope_id="PROJECT", allowed_statuses={"completed"},
                ):
                    errors.append(f"{prefix}: {message}")
                project_row_receipts.append((prefix, "producer_receipt_id", row["evidence_receipt_id"].strip()))
            elif current_claim_receipt and row["evidence_receipt_id"].strip():
                membership = item_membership
                expected_batch_id = membership.get("batch_id", "") if membership else ("PROJECT" if external_route and row["claim_type"] == "novel-sense" else "")
                for message in validate_task_receipt_role(
                    receipts,
                    receipt_id=row["evidence_receipt_id"].strip(),
                    role="producer",
                    stage="M2",
                    scope_id=expected_batch_id,
                    allowed_statuses={"completed"},
                ):
                    errors.append(f"{prefix}: {message}")
                if membership and row["evidence_receipt_id"].strip() != membership[
                    "producer_receipt_id"
                ]:
                    errors.append(f"{prefix}: evidence receipt is not the item's M2 package producer")
            # v2 historical claims retain their original source IDs without
            # requiring those unselected sources in the current registry.
            if (current_claim_receipt and row["source_id"]
                    and row["source_id"] not in known_research_sources):
                errors.append(
                    f"{prefix}: unknown source_id {row['source_id']!r}"
                )
            source_metadata = research_source_metadata.get(row["source_id"])
            if source_metadata is not None:
                if source_metadata["language"].split("-", 1)[0] == "en":
                    errors.append(
                        f"{prefix}: M2 Chinese-origin claims must not use an English-language source"
                    )
                if (
                    row["claim_type"] in {"form", "novel-sense", "authorial-formation"}
                    and source_metadata["tier"] == "project-authority"
                    and source_metadata["source_kind"] == "local-corpus"
                ):
                    supported_novel_usage[row["item_id"]] += 1
                if (
                    row["claim_type"]
                    in {
                        "form",
                        "historical-sense",
                        "established-sense",
                        "allusion",
                        "name-structure",
                        "authorial-formation",
                    }
                    and (row["lineage"] != "uncertain" or inherited_claim)
                    and source_metadata["tier"] in UPSTREAM_CHINESE_SOURCE_TIERS
                    and source_metadata["authority_level"]
                    in {"primary", "scholarly", "institutional"}
                    and (
                        source_metadata["language"] == "multilingual"
                        or source_metadata["language"].split("-", 1)[0]
                        in {"zh", "sa", "pi"}
                    )
                ):
                    supported_upstream_origins[row["item_id"]] += 1
                if row["claim_type"] in {
                    "historical-sense",
                    "established-sense",
                    "allusion",
                    "name-structure",
                } and source_metadata["tier"] not in UPSTREAM_CHINESE_SOURCE_TIERS:
                    errors.append(
                        f"{prefix}: upstream claim requires a qualified primary or scholarly source"
                    )
            if row["accessed_at"]:
                try:
                    datetime.strptime(row["accessed_at"], "%Y-%m-%d")
                except ValueError:
                    errors.append(f"{prefix}: accessed_at must be YYYY-MM-DD")

    reviewed_name_analyses: Counter[str] = Counter()
    final_name_analyses: Counter[str] = Counter()
    final_name_strategy: dict[str, str] = {}
    final_name_pinyin: dict[str, str] = {}
    for row in tables["name-analysis"]:
        prefix = f"data/nomenclature/name-analysis.tsv:{row['_line_number']}"
        item = item_owners.get(row["item_id"])
        if item is None:
            errors.append(f"{prefix}: unknown item_id {row['item_id']!r}")
        if row["structure_type"] not in NOMENCLATURE_NAME_STRUCTURES:
            errors.append(
                f"{prefix}: invalid structure_type {row['structure_type']!r}"
            )
        if row["status"] not in NOMENCLATURE_NAME_ANALYSIS_STATUSES:
            errors.append(f"{prefix}: invalid status {row['status']!r}")
        if row["status"] == "reviewed" and external_route:
            membership = accepted_m2_membership.get(row["item_id"])
            if membership:
                reviewed_name_analyses[row["item_id"]] += 1
                if membership.get("inherited"):
                    if row["name_analysis_id"] not in membership.get("name_analysis_ids", []):
                        errors.append(f"{prefix}: name analysis is outside the inherited member projection")
                    if not row["review_receipt_id"].strip() or not _m2_inherited_receipt_matches(
                        receipts, row["review_receipt_id"].strip(), membership, role="counter-reviewer"
                    ):
                        # A current PROJECT C may actually review the Chinese name
                        # independently of the inherited cultural C. Old DOS labels
                        # and empty receipts confer no such authority.
                        name_errors = validate_task_receipt_role(
                            receipts, receipt_id=row["review_receipt_id"].strip(),
                            role="counter-reviewer", stage="M2", scope_id="PROJECT",
                            allowed_statuses={"completed"},
                        )
                        errors.extend(f"{prefix}: independent Chinese name review: {message}" for message in name_errors)
                        if not name_errors:
                            project_row_receipts.append((prefix, "review_receipt_id", row["review_receipt_id"].strip()))
                else:
                    if row["review_receipt_id"].strip() != membership.get("review_receipt_id", ""):
                        errors.append(f"{prefix}: name review receipt is not the item's M2 package reviewer")
        if row["status"] in {"reviewed", "approved"} and not external_route:
            reviewed_name_analyses[row["item_id"]] += 1
            if not row["review_receipt_id"].strip():
                errors.append(
                    f"{prefix}: reviewed name analysis requires review_receipt_id"
                )
            if row["review_receipt_id"].strip():
                receipt_stage = "M3" if row["status"] == "approved" else "M2"
                membership = (
                    accepted_m3_membership.get(row["item_id"])
                    if receipt_stage == "M3"
                    else accepted_m2_membership.get(row["item_id"])
                )
                expected_scope_id = membership.get("batch_id", "") if membership else ("PROJECT" if external_route and receipt_stage == "M2" else "")
                for message in validate_task_receipt_role(
                    receipts,
                    receipt_id=row["review_receipt_id"].strip(),
                    role="counter-reviewer",
                    stage=receipt_stage,
                    scope_id=expected_scope_id,
                    allowed_statuses={"completed"},
                ):
                    errors.append(f"{prefix}: {message}")
                if (
                    membership
                    and row["review_receipt_id"].strip()
                    != membership["review_receipt_id"]
                ):
                    errors.append(
                        f"{prefix}: name review receipt is not the item's exact {receipt_stage} package reviewer"
                    )
            if row["structure_type"] in {
                "han-surname-given",
                "compound-surname-given",
            }:
                for field_name in ("surname_zh", "given_name_zh"):
                    if not row[field_name].strip():
                        errors.append(
                            f"{prefix}: surname-given analysis requires {field_name}"
                        )
                governed_surfaces = {
                    item["zh_form"] if item is not None else "",
                    *(
                        form["zh_form"]
                        for form in tables["forms"]
                        if form["item_id"] == row["item_id"]
                    ),
                }
                if (
                    item is not None
                    and row["surname_zh"] + row["given_name_zh"]
                    not in governed_surfaces
                ):
                    errors.append(
                        f"{prefix}: surname_zh + given_name_zh must equal the canonical or a controlled Chinese form"
                    )
        if row["status"] == "approved":
            if row["recommended_strategy"] not in NOMENCLATURE_RENDERING_STRATEGIES:
                errors.append(
                    f"{prefix}: approved name analysis requires a valid recommended_strategy"
                )
            if row["recommended_strategy"] == "pinyin" and not row[
                "pinyin_form"
            ].strip():
                errors.append(
                    f"{prefix}: pinyin strategy requires pinyin_form"
                )
            final_name_analyses[row["item_id"]] += 1
            final_name_strategy[row["item_id"]] = row["recommended_strategy"]
            final_name_pinyin[row["item_id"]] = row["pinyin_form"]

    qualified_professional_research: Counter[str] = Counter()
    attested_professional_precedents: Counter[str] = Counter()
    precedent_domains = {
        "sinology",
        "philosophy",
        "religious-studies",
        "buddhist-studies",
        "daoist-studies",
        "history",
        "medicine",
        "astronomy",
        "linguistics",
        "general-lexicography",
        "other",
    }
    for row in tables["english-precedents"]:
        prefix = f"data/nomenclature/english-precedents.tsv:{row['_line_number']}"
        item = item_owners.get(row["item_id"])
        if item is None:
            errors.append(f"{prefix}: unknown item_id {row['item_id']!r}")
        if row["domain"] not in precedent_domains:
            errors.append(f"{prefix}: invalid domain {row['domain']!r}")
        if row["evidence_type"] not in {"attested", "analytical-equivalent"}:
            errors.append(f"{prefix}: invalid evidence_type {row['evidence_type']!r}")
        if row["status"] not in NOMENCLATURE_PRECEDENT_STATUSES:
            errors.append(f"{prefix}: invalid status {row['status']!r}")
        if row["status"] == "verified":
            if item is not None and item["research_status"] not in (
                NOMENCLATURE_ZH_COMPLETE_STATUSES - {"deprecated"}
            ):
                errors.append(
                    f"{prefix}: verified English precedent requires completed Chinese research"
                )
            for field_name in (
                "english_form",
                "source_id",
                "locator",
            ):
                if not row[field_name].strip():
                    errors.append(f"{prefix}: verified precedent requires {field_name}")
            if row["source_id"] and row["source_id"] not in known_research_sources:
                errors.append(
                    f"{prefix}: unknown source_id {row['source_id']!r}"
                )
            source_metadata = research_source_metadata.get(row["source_id"])
            professional_source = bool(
                source_metadata
                and source_metadata["tier"] in PROFESSIONAL_ENGLISH_SOURCE_TIERS
                and source_metadata["source_kind"] in PROFESSIONAL_SOURCE_KINDS
                and source_metadata["authority_level"]
                in {"scholarly", "institutional"}
                and (
                    source_metadata["language"] == "multilingual"
                    or source_metadata["language"].split("-", 1)[0] == "en"
                )
            )
            pinyin_route = accepted_pinyin_source_routes.get(row["item_id"], {})
            orthographic_support = bool(
                row["evidence_type"] == "analytical-equivalent"
                and pinyin_route.get("disposition") == "proper-name-pinyin-route"
                and row["source_id"] in pinyin_route.get("source_ids", [])
                and _is_chinese_orthographic_reference(source_metadata)
            )
            if not professional_source and not orthographic_support:
                errors.append(
                    f"{prefix}: verified English precedent requires a qualified English-language professional source"
                )
            if professional_source:
                qualified_professional_research[row["item_id"]] += 1
            if row["evidence_type"] == "attested":
                if professional_source:
                    attested_professional_precedents[row["item_id"]] += 1

    for row in tables["rendering-candidates"]:
        prefix = f"data/nomenclature/rendering-candidates.tsv:{row['_line_number']}"
        item = item_owners.get(row["item_id"])
        if item is None:
            errors.append(f"{prefix}: unknown item_id {row['item_id']!r}")
        if row["status"] not in NOMENCLATURE_CANDIDATE_STATUSES:
            errors.append(f"{prefix}: invalid status {row['status']!r}")
        if row["status"] == "approved" and item is not None and item[
            "research_status"
        ] not in NOMENCLATURE_ZH_COMPLETE_STATUSES - {"deprecated"}:
            errors.append(
                f"{prefix}: English approval requires completed Chinese research"
            )

    approved_renderings: Counter[str] = Counter()
    approved_rendering_forms: dict[str, str] = {}
    for row in tables["rendering-candidates"]:
        prefix = f"data/nomenclature/rendering-candidates.tsv:{row['_line_number']}"
        if row["strategy"] not in NOMENCLATURE_RENDERING_STRATEGIES:
            errors.append(f"{prefix}: invalid strategy {row['strategy']!r}")
        if row["status"] == "approved":
            approved_renderings[row["item_id"]] += 1
            approved_rendering_forms[row["item_id"]] = row["english_form"].strip()
            for field_name in (
                "english_form",
                "review_receipt_id",
            ):
                if not row[field_name].strip():
                    errors.append(
                        f"{prefix}: approved rendering requires {field_name}"
                    )
            if row["review_receipt_id"].strip():
                membership = accepted_m3_membership.get(row["item_id"])
                for message in validate_task_receipt_role(
                    receipts,
                    receipt_id=row["review_receipt_id"].strip(),
                    role="counter-reviewer",
                    stage="M3",
                    scope_id=membership.get("batch_id", "") if membership else "",
                    allowed_statuses={"completed"},
                ):
                    errors.append(f"{prefix}: {message}")
                if (
                    membership
                    and row["review_receipt_id"].strip()
                    != membership["review_receipt_id"]
                ):
                    errors.append(
                        f"{prefix}: rendering review receipt is not the item's exact M3 package reviewer"
                    )
            item = item_owners.get(row["item_id"])
            if row["english_form"].strip() and not (
                _is_english_script_form(row["english_form"])
                or _is_supported_numeric_title_name(row["english_form"], item)
            ):
                errors.append(
                    f"{prefix}: approved english_form must use an English-script form with Latin letters and no CJK text"
                )
            if item is not None and item["kind"] in NOMENCLATURE_NAME_KINDS:
                if final_name_analyses[row["item_id"]] != 1:
                    errors.append(
                        f"{prefix}: approved name rendering requires exactly one approved name analysis"
                    )
                elif row["strategy"] != final_name_strategy[row["item_id"]]:
                    errors.append(
                        f"{prefix}: rendering strategy disagrees with approved name analysis"
                    )
                elif final_name_strategy[row["item_id"]] == "pinyin" and row[
                    "english_form"
                ] != final_name_pinyin[row["item_id"]]:
                    errors.append(
                        f"{prefix}: pinyin rendering must equal the approved pinyin_form"
                    )

    active_items = [
        row for row in item_owners.values() if row["research_status"] != "deprecated"
    ]
    owner_surface_items: defaultdict[tuple[str, str], list[str]] = defaultdict(list)
    for row in active_items:
        if row["canonical_owner_id"]:
            owner_surface_items[(row["canonical_owner_id"], row["zh_form"])].append(
                row["item_id"]
            )
    for (owner_id, zh_form), item_ids in sorted(owner_surface_items.items()):
        if len(item_ids) > 1:
            errors.append(
                f"{owner_id}/{zh_form}: one canonical owner surface is claimed by "
                f"multiple independent nomenclature items {item_ids}"
            )
    canonical_promotions: dict[str, bool] = {}
    if required_seed_forms is None:
        entity_by_id = {
            row["entity_id"]: row for row in loaded_seed_tables.get("entities", [])
        }
        term_by_id = {
            row["term_id"]: row for row in loaded_seed_tables.get("terms", [])
        }
        aliases_by_owner_and_form = {
            (row["entity_id"], row["zh_alias"]): row
            for row in loaded_seed_tables.get("aliases", [])
        }
        variants_by_owner_and_form = {
            (row["term_id"], row["zh_variant"]): row
            for row in loaded_seed_tables.get("term-variants", [])
        }
        for item in active_items:
            item_id = item["item_id"]
            owner_id = item["canonical_owner_id"]
            english_form = approved_rendering_forms.get(item_id, "")
            promoted = False
            if owner_id.startswith("ENT-"):
                entity = entity_by_id.get(owner_id)
                alias = aliases_by_owner_and_form.get((owner_id, item["zh_form"]))
                if entity is not None and item["zh_form"] == entity["zh_canonical"]:
                    promoted = bool(
                        entity["status"] == "approved"
                        and entity["en_preferred"] == english_form
                    )
                elif alias is not None:
                    promoted = bool(
                        alias["status"] == "approved"
                        and alias["en_alias"] == english_form
                    )
            elif owner_id.startswith("TERM-"):
                term = term_by_id.get(owner_id)
                variant = variants_by_owner_and_form.get((owner_id, item["zh_form"]))
                if term is not None and item["zh_form"] == term["zh"]:
                    promoted = bool(
                        term["status"] == "approved"
                        and term["en_preferred"] == english_form
                    )
                elif term is not None and variant is not None:
                    promoted = bool(
                        term["status"] == "approved"
                        and variant["status"] == "approved"
                        and term["en_preferred"] == english_form
                    )
            # Only this invocation's fully validated accepted package can
            # supply a representation. There is no caller override/allowlist.
            if not promoted and item_id in accepted_promotion_representations:
                promoted = True
            canonical_promotions[item_id] = promoted
    active_item_by_id = {row["item_id"]: row for row in active_items}
    if external_route:
        # Keep the legacy ledger byte-preserved; v2 does not rerun the
        # retired whole-book N0 rereview/recovery validation.
        inventory_coverage = {
            "valid": None,
            "complete": None,
            "not_revalidated": True,
            "errors": [],
            "warnings": [],
        }
    else:
        inventory_coverage = validate_n0_inventory_coverage(
            corpus,
            item_owners,
            coverage_path=effective_coverage_path,
            receipt_path=receipt_path,
        )
        errors.extend(inventory_coverage["errors"])
        warnings.extend(inventory_coverage["warnings"])
    active_primary_surface_owners: defaultdict[str, set[str]] = defaultdict(set)
    for row in active_items:
        if row["source_status"] != "source-question":
            active_primary_surface_owners[row["zh_form"]].add(row["item_id"])
    missing_seed_obligations: list[str] = []
    for obligation in seed_obligations:
        matching_items = [
            active_item_by_id[item_id]
            for item_id in active_primary_surface_owners.get(
                obligation["zh_form"], set()
            )
            if item_id in active_item_by_id
        ]
        if not any(
            item["kind"] in obligation["allowed_kinds"]
            and item["depth"] in obligation["allowed_depths"]
            and (
                obligation.get("canonical_owner_id") is None
                or item["canonical_owner_id"]
                == obligation["canonical_owner_id"]
            )
            for item in matching_items
        ):
            missing_seed_obligations.append(obligation["obligation_id"])
    chinese_rows_complete = bool(active_items) and all(
        row["research_status"] == "deprecated"
        or (
            row["research_status"] in NOMENCLATURE_ZH_COMPLETE_STATUSES
            and row["source_status"] != "source-question"
            and accepted_chinese_dossiers[row["item_id"]] == 1
            and supported_novel_usage[row["item_id"]] >= 1
            and (
                row["depth"] not in {"A", "B"}
                or supported_upstream_origins[row["item_id"]] >= 1
                or row["item_id"] in dossier_no_upstream_items
            )
            and all(
                form["source_status"] != "source-question"
                for form in form_rows_by_item[row["item_id"]]
            )
            and (
                row["kind"] not in NOMENCLATURE_NAME_KINDS
                or reviewed_name_analyses[row["item_id"]] >= 1
            )
        )
        for row in item_owners.values()
    )
    if external_route:
        origins_by_id = {row["claim_id"]: row for row in tables["chinese-origins"]}
        inherited_claim_ids = {
            claim_id
            for membership in external_screening["inherited_membership"].values()
            for claim_id in membership.get("claim_ids", [])
        }
        for group in external_screening["groups"]:
            for key in group["required_claim_ids"]:
                claim = origins_by_id[key]
                source = research_source_metadata.get(claim["source_id"], {})
                if (
                    (claim["lineage"] == "uncertain" and key not in inherited_claim_ids)
                    or source.get("tier") not in UPSTREAM_CHINESE_SOURCE_TIERS
                    or source.get("authority_level") not in {"primary", "scholarly", "institutional"}
                    or source.get("language", "").split("-", 1)[0]
                    not in {"zh", "sa", "pi", "multilingual"}
                ):
                    errors.append(f"{key}: required external evidence is not a qualified Chinese cultural source")
                locator = source.get("locator", "").lower()
                if any(host in locator for host in ("webnovel.com", "wuxiaworld.com", "novelupdates.com", "qidian.com", "zongheng.com", "17k.com", "jjwxc.net")):
                    errors.append(f"{key}: excluded novel translation/platform source")
            for item_id in group["item_ids"]:
                if item_owners[item_id]["kind"] in NOMENCLATURE_NAME_KINDS:
                    analyses = [row for row in tables["name-analysis"] if row["item_id"] == item_id and row["status"] != "superseded"]
                    if len(analyses) != 1:
                        errors.append(f"{item_id}: M2 v2 requires the inherited/established Chinese name structure before M3")
    required_external_complete = False
    if external_route:
        required_external_complete = bool(external_screening["valid"] and external_screening["complete"] and all(
            accepted_chinese_dossiers[key] == 1 and (supported_upstream_origins[key] >= 1 or key in dossier_no_upstream_items)
            for key in external_screening["required_item_ids"]))
        chinese_rows_complete = bool(active_items) and external_screening["complete"] and required_external_complete
        for group in external_screening["groups"]:
            if group["mode"] not in {"reuse", "new-research"}:
                continue
            if group["group_id"] in external_screening["inherited_group_ids"]:
                satisfied = True
            elif group["required_claim_ids"]:
                satisfied = all(accepted_chinese_dossiers[origins_by_id[key]["item_id"]] == 1
                    and supported_upstream_origins[origins_by_id[key]["item_id"]] >= 1 for key in group["required_claim_ids"])
            else:
                satisfied = bool(group["item_ids"]) and all(accepted_chinese_dossiers[key] == 1
                    and key in dossier_no_upstream_items for key in group["item_ids"])
            if satisfied:
                external_screening["external_satisfied_inputs"] += len(group["input_ids"])
        if not required_external_complete:
            errors.append("M2 v2 required external research lacks current independent N1 evidence")
    chinese_complete = bool(
        not errors
        and manifest.get("inventory_frozen")
        and manifest.get("chinese_research_complete")
        and chinese_rows_complete
        and not missing_seed_obligations
        and (external_screening["complete"] if external_route else inventory_coverage["complete"])
    )
    english_rows_complete = bool(active_items) and all(
        row["research_status"] == "approved"
        and bool(row["canonical_owner_id"])
        and approved_renderings[row["item_id"]] == 1
        and accepted_english_dossiers[row["item_id"]] == 1
        for row in active_items
    )
    for row in active_items:
        item_id = row["item_id"]
        if supported_origins[item_id] == 0:
            warnings.append(
                f"{item_id}: no structured Chinese-origin claim is recorded; the accepted M2 dossier must explain the search and disposition"
            )
        elif supported_novel_usage[item_id] == 0:
            warnings.append(
                f"{item_id}: no supported local novel-usage claim is recorded; verify the dossier against its stable context anchor"
            )
        if (
            row["depth"] in {"A", "B"}
            and supported_upstream_origins[item_id] == 0
            and item_id not in dossier_no_upstream_items
        ):
            warnings.append(
                f"{item_id}: no qualified upstream Chinese source is recorded; this is a research-risk warning, not a machine literary verdict"
            )
        if (
            row["research_status"] == "approved"
            and row["depth"] != "D"
            and qualified_professional_research[item_id] == 0
        ):
            warnings.append(
                f"{item_id}: no qualified professional English correspondence is recorded; the accepted M3 dossier must justify the naming route"
            )
    canonical_promotion_complete = bool(active_items) and (
        required_seed_forms is not None
        or all(canonical_promotions.get(row["item_id"], False) for row in active_items)
    )
    english_complete = bool(
        chinese_complete
        and manifest.get("english_naming_complete")
        and english_rows_complete
        and canonical_promotion_complete
    )
    if manifest.get("chinese_research_complete") and not chinese_rows_complete:
        errors.append(
            "nomenclature manifest declares Chinese research complete but one or more items lack structural prerequisites or an accepted M2 Codex dossier"
        )
        chinese_complete = False
        english_complete = False
    if manifest.get("chinese_research_complete") and missing_seed_obligations:
        errors.append(
            "nomenclature manifest declares Chinese research complete but omits "
            f"{len(missing_seed_obligations)} typed recall obligations"
        )
        chinese_complete = False
        english_complete = False
    if not external_route and manifest.get("inventory_frozen") and not inventory_coverage["complete"]:
        errors.append(
            "nomenclature manifest freezes N0 inventory before whole-corpus scope coverage is complete"
        )
        chinese_complete = False
        english_complete = False
    if manifest.get("english_naming_complete") and not english_rows_complete:
        errors.append(
            "nomenclature manifest declares English naming complete but one or more active items lack approved status, a canonical owner, exactly one approved rendering, or an accepted M3 Codex dossier"
        )
        english_complete = False
    if manifest.get("english_naming_complete") and not canonical_promotion_complete:
        errors.append(
            "nomenclature manifest declares English naming complete before every active "
            "approved rendering is promoted to its canonical termbase owner"
        )
        english_complete = False
    if not item_owners:
        warnings.append("N0 nomenclature inventory has not started")
    chinese_source_ids = {
        row["source_id"]
        for row in tables["chinese-origins"]
        if row.get("source_id")
    }
    item_projection_fields = (
        "item_id",
        "zh_form",
        "kind",
        "first_source_unit",
        "context_anchor",
        "depth",
        "cultural_density",
        "recurrence_scope",
        "mistranslation_risk",
        "source_status",
        "alignment_issue_ids",
    )
    name_projection_fields = (
        "name_analysis_id",
        "item_id",
        "structure_type",
        "surname_zh",
        "given_name_zh",
        "literal_elements",
        "allusion_or_resonance",
        "relationship_scope",
        "disclosure_constraint",
    )
    chinese_projection = {
        "schema_version": 1,
        "source_critical_sha256": critical_sha256,
        "manifest": {
            "source_layer": manifest.get("source_layer"),
            "source_critical_sha256": manifest.get("source_critical_sha256"),
            "inventory_frozen": manifest.get("inventory_frozen"),
            "chinese_research_complete": manifest.get("chinese_research_complete"),
            "external_novel_translations": manifest.get(
                "external_novel_translations"
            ),
        },
        "items": sorted(
            (
                {
                    **{field: row[field] for field in item_projection_fields},
                    "chinese_stage_status": (
                        "deprecated"
                        if row["research_status"] == "deprecated"
                        else (
                            "complete"
                            if row["research_status"]
                            in NOMENCLATURE_ZH_COMPLETE_STATUSES or (external_route and row["item_id"] in external_screening["covered_item_ids"])
                            else row["research_status"]
                        )
                    ),
                }
                for row in item_owners.values()
            ),
            key=lambda row: row["item_id"],
        ),
        "forms": sorted(
            (
                {key: value for key, value in row.items() if key != "_line_number"}
                for row in tables["forms"]
            ),
            key=lambda row: row["form_id"],
        ),
        "chinese_origins": sorted(
            (
                {key: value for key, value in row.items() if key != "_line_number"}
                for row in tables["chinese-origins"]
            ),
            key=lambda row: row["claim_id"],
        ),
        "name_analysis": sorted(
            (
                {
                    **{field: row[field] for field in name_projection_fields},
                    "chinese_stage_status": (
                        "reviewed"
                        if row["status"] in {"reviewed", "approved"} or (external_route and row["item_id"] in external_screening["covered_item_ids"])
                        else row["status"]
                    ),
                }
                for row in tables["name-analysis"]
            ),
            key=lambda row: row["name_analysis_id"],
        ),
        "m2_dossiers": sorted(
            (
                {
                    key: value
                    for key, value in row.items()
                    if key not in {"_line_number", "notes"}
                }
                for row in tables["dossiers"]
                if row["stage"] == "M2" and row["status"] != "superseded"
            ),
            key=lambda row: row["dossier_id"],
        ),
        "research_sources": sorted(
            (
                research_source_metadata[source_id]
                for source_id in chinese_source_ids
                if source_id in research_source_metadata
            ),
            key=lambda row: row["source_id"],
        ),
        "seed_obligations": sorted(
            (
                {
                    "obligation_id": obligation["obligation_id"],
                    "zh_form": obligation["zh_form"],
                    "allowed_kinds": sorted(obligation["allowed_kinds"]),
                    "allowed_depths": sorted(obligation["allowed_depths"]),
                    "canonical_owner_id": obligation.get("canonical_owner_id"),
                }
                for obligation in seed_obligations
            ),
            key=lambda row: row["obligation_id"],
        ),
        "n0_inventory_coverage_sha256": (
            sha256_bytes(effective_coverage_path.read_bytes())
            if effective_coverage_path.exists()
            else None
        ),
    }
    if external_route:
        chinese_projection["schema_version"] = 2
        chinese_projection["acceptance_profile"] = M2_EXTERNAL_PROFILE
        chinese_projection["manifest"]["acceptance_profile"] = M2_EXTERNAL_PROFILE
        chinese_projection.pop("n0_inventory_coverage_sha256")
        chinese_projection.pop("seed_obligations")
        # PROJECT receipt assignment follows the literary subject lock. Its ID
        # cannot itself alter that subject; retain all claim content/status.
        for claim in chinese_projection["chinese_origins"]:
            claim.pop("evidence_receipt_id", None)
        chinese_projection["external_screening"] = {
            "input_census_sha256": external_screening["input_census_sha256"],
            "screening_sha256": external_screening["screening_sha256"],
            "groups": external_screening["groups"],
        }
    chinese_projection_sha256 = sha256_text(
        json.dumps(
            chinese_projection,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    english_projection = {
        "schema_version": 1,
        "source_critical_sha256": critical_sha256,
        "m2_snapshot_sha256": (
            sha256_bytes(effective_m2_snapshot_path.read_bytes())
            if effective_m2_snapshot_path.exists()
            else None
        ),
        "items": [
            {
                "item_id": row["item_id"],
                "item_subject_sha256": nomenclature_item_subject_sha256(
                    row["item_id"],
                    "M3",
                    item_owners=item_owners,
                    tables=tables,
                    research_source_metadata=research_source_metadata,
                    termbase_tables=loaded_seed_tables,
                ),
            }
            for row in sorted(active_items, key=lambda item: item["item_id"])
        ],
        "accepted_batches": sorted(
            {
                membership["batch_id"]
                for membership in accepted_m3_membership.values()
            }
        ),
    }
    english_projection_sha256 = canonical_payload_sha256(english_projection)
    if project_row_receipts:
        # Resolve the existing PROJECT contract, without requiring a captured
        # snapshot (capture occurs only after this validation succeeds).
        project_report = {
            "acceptance_profile": M2_EXTERNAL_PROFILE, "external_screening": external_screening,
            "chinese_projection_sha256": chinese_projection_sha256, "item_count": len(item_owners),
        }
        document = m2_nomenclature_snapshot_document(project_report, critical_sha256)
        resolved = resolve_accepted_receipt_scope(
            receipts, stage="M2", scope_id="PROJECT", subject_sha256=governed_subject_sha256(document),
        )
        errors.extend(f"M2 current PROJECT row linkage: {message}" for message in resolved["errors"])
        if resolved["valid"]:
            adjudication = receipts["by_id"][resolved["adjudication_receipt_id"]]
            review = receipts["by_id"][adjudication["review_of_receipt_id"]]
            producer = receipts["by_id"][review["review_of_receipt_id"]]
            document.update(producer_receipt_id=producer["receipt_id"], review_receipt_id=review["receipt_id"],
                            adjudication_receipt_id=adjudication["receipt_id"], dossier_path=producer["output_path"])
            for prefix, field, receipt_id in project_row_receipts:
                if receipt_id != document[field]:
                    errors.append(f"{prefix}: row receipt is not the current accepted PROJECT {field}")
            errors.extend(validate_m2_external_project_artifacts(project_report, receipts, document))
        if errors:
            chinese_complete = english_complete = False
    return {
        "valid": not errors,
        **({"acceptance_profile": M2_EXTERNAL_PROFILE, "external_screening": external_screening,
            "required_external_research_complete": required_external_complete,
            "historical_n0": {"status": "retained-not-revalidated"}} if external_route else {}),
        "inventory_frozen": bool(manifest.get("inventory_frozen")),
        "chinese_research_complete": chinese_complete,
        "english_naming_complete": english_complete,
        "english_work_started": bool(
            not v2_english_history and (tables["english-precedents"]
            or tables["rendering-candidates"]
            or early_english_name_analysis
            or early_english_item_status
            or bool(m3_rows_by_item))
        ),
        "item_count": len(item_owners),
        "active_item_count": len(active_items),
        "supported_chinese_origin_claims": sum(supported_origins.values()),
        "supported_novel_usage_claims": sum(supported_novel_usage.values()),
        "supported_upstream_origin_claims": sum(
            supported_upstream_origins.values()
        ),
        "reviewed_name_analyses": sum(reviewed_name_analyses.values()),
        "approved_name_analyses": sum(final_name_analyses.values()),
        "approved_renderings": sum(approved_renderings.values()),
        "accepted_m2_dossiers": sum(accepted_chinese_dossiers.values()),
        "accepted_m3_dossiers": sum(accepted_english_dossiers.values()),
        "task_receipts_valid": bool(receipts["valid"]),
        "canonical_promotions": sum(canonical_promotions.values()),
        "accepted_promotion_representations": accepted_promotion_representations,
        "canonical_promotion_complete": canonical_promotion_complete,
        "chinese_projection_sha256": chinese_projection_sha256,
        "english_projection_sha256": english_projection_sha256,
        "m3_batch_total": len(m3_n2n4_batches(item_owners, tables["dossiers"])),
        "accepted_m3_batches": len(
            {membership["batch_id"] for membership in accepted_m3_membership.values()}
        ),
        "qualified_professional_english_records": sum(
            qualified_professional_research.values()
        ),
        "attested_professional_english_forms": sum(
            attested_professional_precedents.values()
        ),
        "known_seed_obligations_total": len(seed_obligations),
        "known_seed_obligations_covered": len(seed_obligations)
        - len(missing_seed_obligations),
        "inventory_coverage": {
            key: value
            for key, value in inventory_coverage.items()
            if key != "scopes"
        },
        "missing_seed_obligations": missing_seed_obligations,
        "seed_obligations": [
            {
                "obligation_id": obligation["obligation_id"],
                "zh_form": obligation["zh_form"],
                "allowed_kinds": sorted(obligation["allowed_kinds"]),
                "allowed_depths": sorted(obligation["allowed_depths"]),
                "canonical_owner_id": obligation.get("canonical_owner_id"),
            }
            for obligation in seed_obligations
        ],
        "table_rows": {name: len(rows) for name, rows in tables.items()},
        "errors": errors,
        "warnings": warnings,
    }


def nomenclature_markdown(
    report: dict[str, Any], *, m2_report: dict[str, Any] | None = None
) -> str:
    m2_report = m2_report or report
    if report.get("acceptance_profile") == M2_EXTERNAL_PROFILE:
        screening = report["external_screening"]
        return "\n".join([
            "# 中文书外依据筛选与挂接阶段报告", "",
            f"路径：{M2_EXTERNAL_PROFILE}；全阶段数据契约：{'有效' if report['valid'] else '无效'}。",
            f"输入需求处置：{screening['disposed_inputs']:,}/{screening['input_total']:,}；同一条目的锁定版本合并计数并保留全部来源。",
            f"需书外研究的输入：{screening['external_required_inputs']:,}；所挂 N1 外证已具有效独立链的输入：{screening['external_satisfied_inputs']:,}。",
            f"中文结构准备完整：{'是' if m2_report['chinese_research_complete'] else '否'}；正式接受另须 PROJECT 审裁、snapshot 和 gate 锁。",
            "历史 N0 台账保留，本报告不重验；旧2093范围N0复审/恢复义务已退役且未记为完成。",
            "TP 已完成的书内层及其限制直接继承；无需额外外源不等于穷尽考源。", "",
            "既有本书英译和小说平台目录仍在全部依据路径中排除。", "",
        ])
    return "\n".join(
        [
            "# 名词研究阶段报告",
            "",
            f"全阶段数据契约：{'有效' if report['valid'] else '无效'}。",
            f"N0 全量盘点冻结：{'是' if report['inventory_frozen'] else '否'}。",
            f"N0–N1 中文名词考据完成："
            f"{'是' if m2_report['chinese_research_complete'] else '否'}。",
            f"N2–N4 英译命名设计完成："
            f"{'是' if report['english_naming_complete'] else '否'}。",
            f"已登记对象：{report['item_count']:,}；"
            f"支持成立的中文源流主张：{report['supported_chinese_origin_claims']:,}；"
            f"已复核姓名结构分析：{report['reviewed_name_analyses']:,}；"
            f"批准英文定名：{report['approved_renderings']:,}。",
            f"机器已知最低召回义务："
            f"{report['known_seed_obligations_covered']:,}/"
            f"{report['known_seed_obligations_total']:,}；"
            "N0 仍须在此基础上继续全书召回，不能把最低集合当作完整清单。",
            f"N0 逐范围盘点覆盖："
            f"{report['inventory_coverage']['final_scope_count']:,}/"
            f"{report['inventory_coverage']['scope_total']:,}；"
            f"active items {report['inventory_coverage']['active_items_covered']:,}/"
            f"{report['inventory_coverage']['active_items_total']:,}。",
            "",
            "中文名词考据不以英文候选代替；既有本书英译和小说站材料在所有阶段均排除。",
            "",
        ]
    )


def validate_m2_nomenclature_snapshot(
    nomenclature_report: dict[str, Any],
    critical_sha256: str,
    *,
    snapshot_path: Path | None = None,
    receipt_path: Path | None = None,
) -> dict[str, Any]:
    document = load_json(snapshot_path or M2_NOMENCLATURE_SNAPSHOT_PATH)
    expected_keys = {
        "schema_version",
        "status",
        "source_critical_sha256",
        "chinese_projection_sha256",
        "scope_count",
        "item_count",
        "producer_receipt_id",
        "review_receipt_id",
        "adjudication_receipt_id",
        "dossier_path",
        "captured_at",
        "notes",
    }
    errors: list[str] = []
    external_route = nomenclature_report.get("acceptance_profile") == M2_EXTERNAL_PROFILE
    if external_route:
        expected_keys |= {"acceptance_profile", "input_count", "tp_count", "screening_sha256", "prior_snapshot"}
    if set(document) != expected_keys:
        errors.append("m2-chinese-nomenclature-snapshot.json keys mismatch")
    if document.get("schema_version") != (2 if external_route else 1):
        errors.append("M2 snapshot schema/profile differs from the current route")
    status = document.get("status")
    if status not in {"not-started", "captured", "stale"}:
        errors.append(f"M2 snapshot invalid status {status!r}")
    if not isinstance(document.get("notes"), str):
        errors.append("M2 snapshot notes must be a string")
    for field_name in ("scope_count", "item_count"):
        if not isinstance(document.get(field_name), int) or document.get(field_name) < 0:
            errors.append(f"M2 snapshot {field_name} must be a non-negative integer")
    for field_name in ("source_critical_sha256", "chinese_projection_sha256"):
        value = document.get(field_name)
        if value is not None and (
            not isinstance(value, str) or not re.fullmatch(r"[A-F0-9]{64}", value)
        ):
            errors.append(f"M2 snapshot {field_name} must be null or SHA-256")
    has_work = bool(
        status != "not-started"
        or document.get("source_critical_sha256") is not None
        or document.get("chinese_projection_sha256") is not None
        or document.get("scope_count")
        or document.get("item_count")
        or any(
            document.get(field_name) is not None
            for field_name in (
                "producer_receipt_id",
                "review_receipt_id",
                "adjudication_receipt_id",
                "dossier_path",
            )
        )
        or document.get("captured_at") is not None
    )
    receipts = validate_task_receipts(receipt_path)
    if not receipts["valid"]:
        errors.extend(
            f"Codex task receipts: {message}" for message in receipts["errors"]
        )
    receipt_validation = validate_codex_artifact_receipts(
        document,
        receipts,
        stage="M2",
        scope_id="PROJECT",
        producer_required=status == "captured",
        review_required=status == "captured",
        acceptance_required=status == "captured",
        validate_references=status != "stale",
        subject_sha256=governed_subject_sha256(document),
    )
    errors.extend(
        f"M2 snapshot receipts: {message}"
        for message in receipt_validation["errors"]
    )
    if status == "not-started" and has_work:
        errors.append("not-started M2 snapshot must not contain captured evidence")
    if status == "captured":
        if not nomenclature_report.get("chinese_research_complete"):
            errors.append("M2 snapshot cannot capture incomplete Chinese research")
        if document.get("source_critical_sha256") != critical_sha256:
            errors.append("M2 snapshot source hash is stale")
        if document.get("chinese_projection_sha256") != nomenclature_report.get(
            "chinese_projection_sha256"
        ):
            errors.append("M2 snapshot Chinese-only projection has drifted")
        expected_scope_count = 0 if external_route else int(
            nomenclature_report.get("inventory_coverage", {}).get("scope_total", 0)
        )
        if external_route:
            screening = nomenclature_report["external_screening"]
            if document.get("acceptance_profile") != M2_EXTERNAL_PROFILE or document.get("input_count") != screening["input_total"] or document.get("tp_count") != M2_EXTERNAL_TP_COUNT or document.get("screening_sha256") != screening["screening_sha256"]:
                errors.append("M2 v2 snapshot input/profile/screening binding differs")
            if document.get("prior_snapshot") != screening["prior_snapshot"]:
                errors.append("M2 v2 snapshot historical predecessor differs")
            errors.extend(validate_m2_external_project_artifacts(nomenclature_report, receipts, document))
        if document.get("scope_count") != expected_scope_count:
            errors.append("M2 snapshot scope_count differs from the N0 census")
        if document.get("item_count") != nomenclature_report.get("item_count"):
            errors.append("M2 snapshot item_count differs from the N0 inventory")
        if external_route and any(type(document.get(field)) is not int or document[field] < 0 for field in ("scope_count", "item_count", "input_count", "tp_count")):
            errors.append("M2 v2 snapshot counts must be actual non-negative integers")
        adjudication_row = receipts.get("by_id", {}).get(
            document.get("adjudication_receipt_id"), {}
        )
        not_before = adjudication_row.get("_created_at_datetime")
        errors.extend(
            _evidence_timestamp_errors(
                document.get("captured_at"),
                label="captured M2 snapshot captured_at",
                not_before=(
                    not_before if isinstance(not_before, datetime) else None
                ),
            )
        )
    return {
        "valid": not errors,
        "status": status,
        "has_work": has_work,
        "complete": bool(
            status == "captured"
            and receipt_validation["receipt_chain_accepted"]
            and not errors
        ),
        "receipt_chain_accepted": receipt_validation["receipt_chain_accepted"],
        "errors": errors,
    }


def m3_naming_snapshot_document(
    nomenclature_report: dict[str, Any],
    critical_sha256: str,
    *,
    producer_receipt_id: str | None = None,
    review_receipt_id: str | None = None,
    adjudication_receipt_id: str | None = None,
    dossier_path: str | None = None,
    captured_at: str | None = None,
    m2_snapshot_path: Path = M2_NOMENCLATURE_SNAPSHOT_PATH,
) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "status": "captured",
        "source_critical_sha256": critical_sha256,
        "m2_snapshot_sha256": (
            sha256_bytes(m2_snapshot_path.read_bytes())
            if m2_snapshot_path.exists()
            else None
        ),
        "english_projection_sha256": nomenclature_report.get(
            "english_projection_sha256"
        ),
        "item_count": nomenclature_report.get("active_item_count"),
        "batch_count": nomenclature_report.get("m3_batch_total"),
        "approved_rendering_count": nomenclature_report.get("approved_renderings"),
        "canonical_promotion_count": nomenclature_report.get("canonical_promotions"),
        "producer_receipt_id": producer_receipt_id,
        "review_receipt_id": review_receipt_id,
        "adjudication_receipt_id": adjudication_receipt_id,
        "dossier_path": dossier_path,
        "captured_at": captured_at,
        "notes": M3_NAMING_SNAPSHOT_NOTES,
    }


def m3_naming_snapshot_subject_sha256(
    nomenclature_report: dict[str, Any],
    critical_sha256: str,
    *,
    m2_snapshot_path: Path = M2_NOMENCLATURE_SNAPSHOT_PATH,
) -> str:
    return governed_subject_sha256(
        m3_naming_snapshot_document(
            nomenclature_report,
            critical_sha256,
            m2_snapshot_path=m2_snapshot_path,
        )
    )


def validate_m3_naming_snapshot(
    nomenclature_report: dict[str, Any],
    critical_sha256: str,
    *,
    snapshot_path: Path | None = None,
    receipt_path: Path | None = None,
    m2_snapshot_path: Path | None = None,
) -> dict[str, Any]:
    path = snapshot_path or M3_NAMING_SNAPSHOT_PATH
    upstream_path = m2_snapshot_path or M2_NOMENCLATURE_SNAPSHOT_PATH
    document = load_json(path)
    expected_keys = {
        "schema_version",
        "status",
        "source_critical_sha256",
        "m2_snapshot_sha256",
        "english_projection_sha256",
        "item_count",
        "batch_count",
        "approved_rendering_count",
        "canonical_promotion_count",
        "producer_receipt_id",
        "review_receipt_id",
        "adjudication_receipt_id",
        "dossier_path",
        "captured_at",
        "notes",
    }
    errors: list[str] = []
    if set(document) != expected_keys:
        errors.append("m3-english-naming-snapshot.json keys mismatch")
    if document.get("schema_version") != 1:
        errors.append("M3 snapshot schema_version must be 1")
    status = document.get("status")
    if status not in {"not-started", "captured", "stale"}:
        errors.append(f"M3 snapshot invalid status {status!r}")
    if not isinstance(document.get("notes"), str):
        errors.append("M3 snapshot notes must be a string")
    for field_name in (
        "item_count",
        "batch_count",
        "approved_rendering_count",
        "canonical_promotion_count",
    ):
        if not isinstance(document.get(field_name), int) or document.get(field_name) < 0:
            errors.append(f"M3 snapshot {field_name} must be a non-negative integer")
    for field_name in (
        "source_critical_sha256",
        "m2_snapshot_sha256",
        "english_projection_sha256",
    ):
        value = document.get(field_name)
        if value is not None and (
            not isinstance(value, str) or not re.fullmatch(r"[A-F0-9]{64}", value)
        ):
            errors.append(f"M3 snapshot {field_name} must be null or SHA-256")
    has_work = bool(
        status != "not-started"
        or any(
            document.get(field_name)
            for field_name in (
                "source_critical_sha256",
                "m2_snapshot_sha256",
                "english_projection_sha256",
                "item_count",
                "batch_count",
                "approved_rendering_count",
                "canonical_promotion_count",
                "producer_receipt_id",
                "review_receipt_id",
                "adjudication_receipt_id",
                "dossier_path",
                "captured_at",
            )
        )
    )
    receipts = validate_task_receipts(receipt_path)
    if not receipts["valid"]:
        errors.extend(f"Codex task receipts: {message}" for message in receipts["errors"])
    receipt_validation = validate_codex_artifact_receipts(
        document,
        receipts,
        stage="M3",
        scope_id="PROJECT",
        producer_required=status == "captured",
        review_required=status == "captured",
        acceptance_required=status == "captured",
        validate_references=status != "stale",
        subject_sha256=governed_subject_sha256(document),
    )
    errors.extend(
        f"M3 snapshot receipts: {message}" for message in receipt_validation["errors"]
    )
    if status == "not-started" and has_work:
        errors.append("not-started M3 snapshot must not contain captured evidence")
    if status == "captured":
        if not nomenclature_report.get("english_naming_complete"):
            errors.append("M3 snapshot cannot capture incomplete English naming")
        if document.get("source_critical_sha256") != critical_sha256:
            errors.append("M3 snapshot source hash is stale")
        current_m2_hash = (
            sha256_bytes(upstream_path.read_bytes()) if upstream_path.exists() else None
        )
        if document.get("m2_snapshot_sha256") != current_m2_hash:
            errors.append("M3 snapshot M2 input has drifted")
        if document.get("english_projection_sha256") != nomenclature_report.get(
            "english_projection_sha256"
        ):
            errors.append("M3 snapshot English projection has drifted")
        expected_counts = {
            "item_count": nomenclature_report.get("active_item_count"),
            "batch_count": nomenclature_report.get("m3_batch_total"),
            "approved_rendering_count": nomenclature_report.get(
                "approved_renderings"
            ),
            "canonical_promotion_count": nomenclature_report.get(
                "canonical_promotions"
            ),
        }
        for field_name, expected_value in expected_counts.items():
            if document.get(field_name) != expected_value:
                errors.append(f"M3 snapshot {field_name} differs from final naming data")
        adjudication_row = receipts.get("by_id", {}).get(
            document.get("adjudication_receipt_id"), {}
        )
        not_before = adjudication_row.get("_created_at_datetime")
        errors.extend(
            _evidence_timestamp_errors(
                document.get("captured_at"),
                label="captured M3 snapshot captured_at",
                not_before=(
                    not_before if isinstance(not_before, datetime) else None
                ),
            )
        )
    return {
        "valid": not errors,
        "status": status,
        "has_work": has_work,
        "complete": bool(
            status == "captured"
            and receipt_validation["receipt_chain_accepted"]
            and not errors
        ),
        "receipt_chain_accepted": receipt_validation["receipt_chain_accepted"],
        "errors": errors,
    }


def capture_m3_naming_snapshot(
    nomenclature_report: dict[str, Any],
    critical_sha256: str,
    *,
    output_path: Path = M3_NAMING_SNAPSHOT_PATH,
    receipt_path: Path | None = None,
    m2_snapshot_path: Path = M2_NOMENCLATURE_SNAPSHOT_PATH,
    captured_at: str | None = None,
    replace_stale: bool = False,
) -> dict[str, Any]:
    if (
        not nomenclature_report.get("valid")
        or not nomenclature_report.get("english_naming_complete")
        or not nomenclature_report.get("canonical_promotion_complete")
    ):
        raise PipelineError("Cannot capture M3 snapshot before complete valid N2-N4 naming")
    receipts = validate_task_receipts(receipt_path)
    if not receipts["valid"]:
        raise PipelineError(
            "Cannot capture M3 snapshot from an invalid receipt registry: "
            + "; ".join(receipts["errors"][:8])
        )
    by_id = receipts["by_id"]
    adjudication_ids = [
        receipt_id
        for receipt_id, receipt in by_id.items()
        if receipt["role"] == "adjudicator"
        and receipt["stage"] == "M3"
        and receipt["scope_id"] == "PROJECT"
        and receipt["status"] == "accepted"
    ]
    if len(adjudication_ids) != 1:
        raise PipelineError(
            "M3 snapshot capture requires exactly one accepted PROJECT adjudication, "
            f"found {len(adjudication_ids)}"
        )
    adjudication_id = adjudication_ids[0]
    adjudication = by_id[adjudication_id]
    review_id = adjudication["review_of_receipt_id"]
    review = by_id.get(review_id)
    producer_id = review["review_of_receipt_id"] if review is not None else ""
    producer = by_id.get(producer_id)
    if review is None or producer is None:
        raise PipelineError("M3 PROJECT adjudication does not resolve a complete chain")
    if any(
        _receipt_output_path_is_staging(path)
        for path in (
            producer["output_path"],
            review["output_path"],
            adjudication["output_path"],
        )
    ):
        raise PipelineError("M3 PROJECT chain still points into staging")
    actual_captured_at = captured_at or (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )
    if not _is_timezone_aware_iso8601(actual_captured_at):
        raise PipelineError("M3 snapshot captured_at must be timezone-aware ISO-8601")
    document = m3_naming_snapshot_document(
        nomenclature_report,
        critical_sha256,
        producer_receipt_id=producer_id,
        review_receipt_id=review_id,
        adjudication_receipt_id=adjudication_id,
        dossier_path=producer["output_path"],
        captured_at=actual_captured_at,
        m2_snapshot_path=m2_snapshot_path,
    )
    chain_errors = validate_receipt_chain(
        receipts,
        producer_receipt_id=producer_id,
        review_receipt_id=review_id,
        adjudication_receipt_id=adjudication_id,
        stage="M3",
        scope_id="PROJECT",
        dossier_path=producer["output_path"],
        subject_sha256=governed_subject_sha256(document),
    )
    if chain_errors:
        raise PipelineError(
            "M3 PROJECT receipt chain does not govern the current snapshot: "
            + "; ".join(chain_errors)
        )
    replaced_raw: bytes | None = None
    replacing_stale = False
    if output_path.exists():
        replaced_raw = output_path.read_bytes()
        existing = load_json(output_path)
        if existing.get("status") == "captured":
            existing_report = validate_m3_naming_snapshot(
                nomenclature_report,
                critical_sha256,
                snapshot_path=output_path,
                receipt_path=receipt_path,
                m2_snapshot_path=m2_snapshot_path,
            )
            if existing_report["complete"]:
                return existing_report
            raise PipelineError("Refusing to overwrite an invalid or stale captured M3 snapshot")
        if existing.get("status") == "stale" and replace_stale:
            old_ids_ordered = [existing.get(f) for f in (
                "producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"
            )]
            old_ids = set(old_ids_ordered)
            old_rows = [by_id.get(r, {}) for r in old_ids_ordered]
            old_statuses = {r.get("status") for r in old_rows}
            if (len(old_ids) != 3 or old_ids & {producer_id, review_id, adjudication_id}
                    or len(old_statuses) != 1 or not old_statuses <= {"stale", "superseded"}
                    or [r.get("role") for r in old_rows] != ["producer", "counter-reviewer", "adjudicator"]
                    or any(r.get("stage") != "M3" or r.get("scope_id") != "PROJECT" for r in old_rows)
                    or old_rows[0].get("review_of_receipt_id") != ""
                    or old_rows[1].get("review_of_receipt_id") != old_ids_ordered[0]
                    or old_rows[2].get("review_of_receipt_id") != old_ids_ordered[1]
                    or old_rows[1].get("input_sha256") != old_rows[0].get("output_sha256")
                    or old_rows[2].get("input_sha256") != old_rows[1].get("output_sha256")):
                raise PipelineError("M3 stale replacement requires the closed old chain and a new PROJECT chain")
            expected_predecessor = {**existing, "status": "captured"}
            archived = False
            for witness in (output_path.parent / "history").glob(f"{output_path.stem}-*.json"):
                witness_raw = witness.read_bytes()
                if (witness.name == f"{output_path.stem}-{sha256_bytes(witness_raw)}.json"
                        and json.loads(witness_raw) == expected_predecessor):
                    archived = True
                    break
            if not archived:
                raise PipelineError("M3 stale replacement requires its exact hash-named captured predecessor archive")
            replacing_stale = True
        elif existing.get("status") != "not-started":
            raise PipelineError(
                f"Refusing to overwrite M3 snapshot status {existing.get('status')!r}"
            )
    staging_dir = ROOT / "build" / "staging"
    staging_dir.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        fd, temporary_name = tempfile.mkstemp(
            prefix="m3-snapshot-candidate-", suffix=".json", dir=staging_dir
        )
        os.close(fd)
        temporary_path = Path(temporary_name)
        write_json(temporary_path, document)
        report = validate_m3_naming_snapshot(
            nomenclature_report,
            critical_sha256,
            snapshot_path=temporary_path,
            receipt_path=receipt_path,
            m2_snapshot_path=m2_snapshot_path,
        )
        if not report["valid"] or not report["complete"]:
            raise PipelineError(
                "M3 snapshot candidate failed validation: "
                + "; ".join(report["errors"][:12])
            )
        if replaced_raw is not None and output_path.read_bytes() != replaced_raw:
            raise PipelineError("M3 snapshot changed during capture preflight")
        if replacing_stale:
            assert replaced_raw is not None
            stale_archive = output_path.parent / "history" / f"{output_path.stem}-{sha256_bytes(replaced_raw)}.json"
            if stale_archive.exists() and stale_archive.read_bytes() != replaced_raw:
                raise PipelineError("M3 stale snapshot archive collision")
            _atomic_replace_file_set({
                stale_archive: replaced_raw, output_path: temporary_path.read_bytes()
            })
        else:
            atomic_write_bytes(output_path, temporary_path.read_bytes())
        return report
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def nomenclature_seed_template(report: dict[str, Any]) -> str:
    header = (
        "obligation_id",
        "zh_form",
        "allowed_kinds",
        "allowed_depths",
        "canonical_owner_id",
        "coverage_status",
    )
    missing = set(report["missing_seed_obligations"])
    lines = ["\t".join(header)]
    for obligation in report["seed_obligations"]:
        row = {
            **obligation,
            "allowed_kinds": ";".join(obligation["allowed_kinds"]),
            "allowed_depths": ";".join(obligation["allowed_depths"]),
            "canonical_owner_id": obligation["canonical_owner_id"] or "",
            "coverage_status": (
                "missing"
                if obligation["obligation_id"] in missing
                else "represented"
            ),
        }
        lines.append("\t".join(str(row[field]) for field in header))
    return "\n".join(lines) + "\n"


def validate_pilot_approval(
    corpus: Corpus,
    critical_sha256: str,
    *,
    entry_authorized: bool,
    path: Path = PILOT_APPROVAL_PATH,
    receipt_path: Path | None = None,
) -> dict[str, Any]:
    errors: list[str] = []
    receipts = validate_task_receipts(receipt_path)
    if not receipts["valid"]:
        errors.extend(
            f"Codex task receipts: {message}" for message in receipts["errors"]
        )
    document = load_json(path)
    expected_keys = {
        "schema_version",
        "status",
        "source_critical_sha256",
        "nomenclature_manifest_sha256",
        "style_guide_sha256",
        "required_categories",
        "samples",
        "producer_receipt_id",
        "review_receipt_id",
        "adjudication_receipt_id",
        "dossier_path",
        "updated_at",
        "notes",
    }
    if set(document) != expected_keys:
        errors.append(
            "pilot-approval.json keys mismatch; "
            f"missing={sorted(expected_keys - set(document))}, "
            f"unknown={sorted(set(document) - expected_keys)}"
        )
    if document.get("schema_version") != 1:
        errors.append("pilot-approval.json schema_version must be 1")
    status = document.get("status")
    if status not in {"not-started", "in-progress", "in-review", "approved", "stale"}:
        errors.append(f"pilot-approval.json invalid status {status!r}")
    required_categories_value = document.get("required_categories")
    required_categories: list[str] = []
    if not isinstance(required_categories_value, list) or not required_categories_value:
        errors.append(
            "pilot-approval.json required_categories must be a non-empty array"
        )
    else:
        for index, value in enumerate(required_categories_value, start=1):
            if not isinstance(value, str) or not value.strip():
                errors.append(
                    "pilot-approval.json required_categories "
                    f"entry {index} must be a non-empty string"
                )
                continue
            normalized = value.strip()
            if value != normalized:
                errors.append(
                    "pilot-approval.json required_categories "
                    f"entry {index} must not contain surrounding whitespace"
                )
            required_categories.append(normalized)
        if len(required_categories) != len(set(required_categories)):
            errors.append(
                "pilot-approval.json required_categories must not contain duplicates"
            )
    required_category_set = set(required_categories)
    samples = document.get("samples")
    if not isinstance(samples, list):
        errors.append("pilot-approval.json samples must be an array")
        samples = []
    if not isinstance(document.get("notes"), str):
        errors.append("pilot-approval.json notes must be a string")
    for field_name in (
        "source_critical_sha256",
        "nomenclature_manifest_sha256",
        "style_guide_sha256",
    ):
        value = document.get(field_name)
        if value is not None and (
            not isinstance(value, str) or not re.fullmatch(r"[A-F0-9]{64}", value)
        ):
            errors.append(f"pilot-approval.json {field_name} must be null or SHA-256")

    has_work = status != "not-started" or bool(samples)
    if has_work and status != "stale" and not entry_authorized:
        errors.append("pilot work is forbidden before M3 English naming is accepted")
    top_receipt_report = validate_codex_artifact_receipts(
        document,
        receipts,
        stage="M4",
        scope_id="PROJECT-M4-PILOT",
        producer_required=status in {"in-review", "approved"},
        review_required=status == "approved",
        acceptance_required=status == "approved",
        validate_references=status != "stale",
        subject_sha256=governed_subject_sha256(document),
    )
    errors.extend(
        f"pilot-approval.json: {message}"
        for message in top_receipt_report["errors"]
    )
    unit_by_id = {unit.source_unit_id: unit for unit in corpus.units}
    paragraphs_by_unit: defaultdict[str, set[str]] = defaultdict(set)
    paragraph_order: dict[str, int] = {}
    for paragraph in corpus.paragraphs:
        paragraphs_by_unit[paragraph.source_unit_id].add(paragraph.paragraph_id)
        paragraph_order[paragraph.paragraph_id] = paragraph.ordinal
    source_declaring_samples: defaultdict[str, set[int]] = defaultdict(set)
    for sample_index, sample in enumerate(samples, start=1):
        if not isinstance(sample, dict):
            continue
        declared_source_ids = sample.get("source_paragraph_ids")
        if not isinstance(declared_source_ids, list):
            continue
        for paragraph_id in declared_source_ids:
            if isinstance(paragraph_id, str):
                source_declaring_samples[paragraph_id].add(sample_index)
    cross_sample_source_ids = sorted(
        paragraph_id
        for paragraph_id, sample_indexes in source_declaring_samples.items()
        if len(sample_indexes) > 1
    )
    if cross_sample_source_ids:
        errors.append(
            "pilot-approval.json source paragraphs must not be declared by multiple "
            f"samples: {cross_sample_source_ids}"
        )
    seen_sample_ids: set[str] = set()
    approved_categories: set[str] = set()
    seen_target_segment_ids: set[str] = set()
    target_segment_count = 0
    sample_keys = {
        "sample_id",
        "category",
        "source_unit_id",
        "source_paragraph_ids",
        "source_unit_critical_sha256",
        "target_segments",
        "status",
        "notes",
    }
    for index, sample in enumerate(samples, start=1):
        prefix = f"pilot-approval.json sample {index}"
        if not isinstance(sample, dict):
            errors.append(f"{prefix}: must be an object")
            continue
        if set(sample) != sample_keys:
            errors.append(f"{prefix}: keys mismatch")
            continue
        sample_id = sample["sample_id"]
        if not isinstance(sample_id, str) or not re.fullmatch(r"PILOT-[0-9]{3}", sample_id):
            errors.append(f"{prefix}: invalid sample_id {sample_id!r}")
        elif sample_id in seen_sample_ids:
            errors.append(f"{prefix}: duplicate sample_id {sample_id}")
        else:
            seen_sample_ids.add(sample_id)
        category = sample["category"]
        if not isinstance(category, str) or not category.strip():
            errors.append(f"{prefix}: invalid category {category!r}")
        elif category not in required_category_set:
            errors.append(
                f"{prefix}: category {category!r} is not declared in "
                "required_categories"
            )
        sample_status = sample["status"]
        if not isinstance(sample_status, str) or sample_status not in {
            "draft",
            "in-review",
            "approved",
            "stale",
        }:
            errors.append(f"{prefix}: invalid status {sample_status!r}")
        source_unit_id = sample["source_unit_id"]
        source_key = source_unit_id if isinstance(source_unit_id, str) else ""
        unit = unit_by_id.get(source_key)
        if unit is None:
            errors.append(f"{prefix}: unknown source_unit_id {source_unit_id!r}")
        elif sample["source_unit_critical_sha256"] != unit.critical_sha256:
            errors.append(f"{prefix}: stale source_unit_critical_sha256")
        source_ids = sample["source_paragraph_ids"]
        if not isinstance(source_ids, list) or not source_ids or not all(
            isinstance(value, str) for value in source_ids
        ):
            errors.append(f"{prefix}: source_paragraph_ids must be non-empty strings")
            source_ids = []
        elif len(source_ids) != len(set(source_ids)):
            errors.append(f"{prefix}: duplicate source_paragraph_ids")
        known_declared_ordinals = [
            paragraph_order[value]
            for value in source_ids
            if value in paragraphs_by_unit.get(source_key, set())
        ]
        if known_declared_ordinals != sorted(known_declared_ordinals):
            errors.append(f"{prefix}: source_paragraph_ids are out of source order")
        unknown_source_ids = sorted(
            set(source_ids) - paragraphs_by_unit.get(source_key, set())
        )
        if unknown_source_ids:
            errors.append(f"{prefix}: unknown source_paragraph_ids {unknown_source_ids}")
        target_segments = sample["target_segments"]
        if not isinstance(target_segments, list) or not target_segments:
            errors.append(f"{prefix}: target_segments must be a non-empty array")
            target_segments = []
        target_segment_count += len(target_segments)
        covered_source_ids: set[str] = set()
        declared_source_set = set(source_ids)
        previous_source_ordinal = -1
        for target_index, segment in enumerate(target_segments, start=1):
            segment_prefix = f"{prefix} target segment {target_index}"
            if not isinstance(segment, dict) or set(segment) != {
                "target_segment_id",
                "source_paragraph_ids",
                "en",
            }:
                errors.append(f"{segment_prefix}: keys mismatch")
                continue
            target_id = segment["target_segment_id"]
            if not isinstance(target_id, str) or not re.fullmatch(
                rf"{re.escape(source_unit_id if isinstance(source_unit_id, str) else '')}-T[0-9]{{4}}",
                target_id,
            ):
                errors.append(
                    f"{segment_prefix}: target_segment_id must belong to {source_unit_id}"
                )
            elif target_id in seen_target_segment_ids:
                errors.append(f"{segment_prefix}: duplicate target_segment_id {target_id}")
            else:
                seen_target_segment_ids.add(target_id)
            segment_source_ids = segment["source_paragraph_ids"]
            if not isinstance(segment_source_ids, list) or not segment_source_ids or not all(
                isinstance(value, str) for value in segment_source_ids
            ):
                errors.append(
                    f"{segment_prefix}: source_paragraph_ids must be non-empty strings"
                )
                continue
            if len(segment_source_ids) != len(set(segment_source_ids)):
                errors.append(f"{segment_prefix}: duplicate source_paragraph_ids")
            unknown_segment_sources = sorted(
                set(segment_source_ids)
                - paragraphs_by_unit.get(source_key, set())
            )
            if unknown_segment_sources:
                errors.append(
                    f"{segment_prefix}: unknown source paragraphs {unknown_segment_sources}"
                )
            outside_sample_sources = sorted(
                set(segment_source_ids) - declared_source_set
            )
            if outside_sample_sources:
                errors.append(
                    f"{segment_prefix}: source paragraphs are outside the declared "
                    f"sample set {outside_sample_sources}"
                )
            cross_sample_sources = sorted(
                paragraph_id
                for paragraph_id in outside_sample_sources
                if any(
                    sample_index != index
                    for sample_index in source_declaring_samples.get(
                        paragraph_id, set()
                    )
                )
            )
            if cross_sample_sources:
                errors.append(
                    f"{segment_prefix}: source paragraphs belong to another pilot "
                    f"sample {cross_sample_sources}"
                )
            known_segment_ordinals = [
                paragraph_order[value]
                for value in segment_source_ids
                if value in paragraphs_by_unit.get(source_key, set())
            ]
            if known_segment_ordinals != sorted(known_segment_ordinals):
                errors.append(
                    f"{segment_prefix}: source_paragraph_ids are out of source order"
                )
            if (
                known_segment_ordinals
                and min(known_segment_ordinals) < previous_source_ordinal
            ):
                errors.append(
                    f"{segment_prefix}: source alignment moves backward across target segments"
                )
            if known_segment_ordinals:
                previous_source_ordinal = max(
                    previous_source_ordinal, max(known_segment_ordinals)
                )
            if not isinstance(segment["en"], str) or not segment["en"].strip():
                errors.append(f"{segment_prefix}: English snapshot must be non-empty")
            covered_source_ids.update(segment_source_ids)
        if set(source_ids) != covered_source_ids:
            errors.append(
                f"{prefix}: target snapshot source coverage must exactly equal "
                "the pilot source paragraph set"
            )
        if not isinstance(sample["notes"], str):
            errors.append(f"{prefix}: notes must be a string")
        if sample_status == "approved" and category in required_category_set:
            approved_categories.add(category)


    current_hashes = {
        "source_critical_sha256": critical_sha256,
        "nomenclature_manifest_sha256": sha256_bytes(
            NOMENCLATURE_MANIFEST_PATH.read_bytes()
        ),
        "style_guide_sha256": sha256_bytes(
            (ROOT / "docs" / "editorial" / "translation-style-guide.md").read_bytes()
        ),
    }
    if status == "not-started":
        if samples or any(document.get(field) is not None for field in current_hashes):
            errors.append("not-started pilot approval must not contain samples or artifact hashes")
        if (
            any(
                document.get(field_name) is not None
                for field_name in (
                    "producer_receipt_id",
                    "review_receipt_id",
                    "adjudication_receipt_id",
                    "dossier_path",
                )
            )
            or document.get("updated_at") is not None
        ):
            errors.append("not-started pilot approval must not contain approval fields")
    if status == "approved":
        nonapproved_samples = [
            sample.get("sample_id", f"sample-{index}")
            for index, sample in enumerate(samples, start=1)
            if isinstance(sample, dict) and sample.get("status") != "approved"
        ]
        if nonapproved_samples:
            errors.append(
                "approved pilot control may contain only approved samples: "
                f"{nonapproved_samples}"
            )
        for field_name, current_hash in current_hashes.items():
            if document.get(field_name) != current_hash:
                errors.append(f"pilot-approval.json {field_name} is stale")
        missing_categories = [
            category
            for category in required_categories
            if category not in approved_categories
        ]
        if missing_categories:
            errors.append(
                "pilot approval does not contain an approved sample for every "
                f"declared required category: {missing_categories}"
            )
        adjudication_row = receipts.get("by_id", {}).get(
            document.get("adjudication_receipt_id"), {}
        )
        not_before = adjudication_row.get("_created_at_datetime")
        errors.extend(
            _evidence_timestamp_errors(
                document.get("updated_at"),
                label="approved pilot updated_at",
                not_before=(not_before if isinstance(not_before, datetime) else None),
            )
        )
    return {
        "valid": not errors,
        "status": status,
        "has_work": has_work,
        "complete": bool(status == "approved" and not errors),
        "sample_count": len(samples),
        "target_segment_count": target_segment_count,
        "approved_categories": sorted(approved_categories),
        "required_categories": required_categories,
        "producer_receipt_present": top_receipt_report[
            "producer_receipt_present"
        ],
        "review_receipt_present": top_receipt_report["review_receipt_present"],
        "adjudication_receipt_present": top_receipt_report[
            "adjudication_receipt_present"
        ],
        "receipt_chain_accepted": top_receipt_report[
            "receipt_chain_accepted"
        ],
        "errors": errors,
    }


def validate_style_freeze(
    *,
    entry_authorized: bool,
    pilot_report: dict[str, Any],
    path: Path = STYLE_FREEZE_PATH,
    receipt_path: Path | None = None,
) -> dict[str, Any]:
    errors: list[str] = []
    receipts = validate_task_receipts(receipt_path)
    if not receipts["valid"]:
        errors.extend(
            f"Codex task receipts: {message}" for message in receipts["errors"]
        )
    document = load_json(path)
    expected_keys = {
        "schema_version",
        "status",
        "pilot_approval_sha256",
        "nomenclature_manifest_sha256",
        "termbase_manifest_sha256",
        "style_guide_sha256",
        "taste_profile_sha256",
        "producer_receipt_id",
        "review_receipt_id",
        "adjudication_receipt_id",
        "dossier_path",
        "updated_at",
        "notes",
    }
    if set(document) != expected_keys:
        errors.append("style-freeze.json keys mismatch")
    if document.get("schema_version") != 1:
        errors.append("style-freeze.json schema_version must be 1")
    status = document.get("status")
    if status not in {"not-started", "in-progress", "in-review", "frozen", "stale"}:
        errors.append(f"style-freeze.json invalid status {status!r}")
    has_work = status != "not-started"
    if has_work and status != "stale" and not entry_authorized:
        errors.append("style-freeze work is forbidden before M3 English naming is accepted")
    hash_paths = {
        "pilot_approval_sha256": PILOT_APPROVAL_PATH,
        "nomenclature_manifest_sha256": NOMENCLATURE_MANIFEST_PATH,
        "termbase_manifest_sha256": TERMBASE_MANIFEST_PATH,
        "style_guide_sha256": ROOT / "docs" / "editorial" / "translation-style-guide.md",
        "taste_profile_sha256": ROOT / "docs" / "editorial" / "taste-profile.md",
    }
    for field_name in hash_paths:
        value = document.get(field_name)
        if value is not None and (
            not isinstance(value, str) or not re.fullmatch(r"[A-F0-9]{64}", value)
        ):
            errors.append(f"style-freeze.json {field_name} must be null or SHA-256")
    if not isinstance(document.get("notes"), str):
        errors.append("style-freeze.json notes must be a string")
    receipt_report = validate_codex_artifact_receipts(
        document,
        receipts,
        stage="M4",
        scope_id="PROJECT-M4-STYLE",
        producer_required=status in {"in-review", "frozen"},
        review_required=status == "frozen",
        acceptance_required=status == "frozen",
        validate_references=status != "stale",
        subject_sha256=governed_subject_sha256(document),
    )
    errors.extend(
        f"style-freeze.json: {message}"
        for message in receipt_report["errors"]
    )
    if status == "not-started":
        if any(document.get(field_name) is not None for field_name in hash_paths):
            errors.append("not-started style freeze must not contain artifact hashes")
        if (
            any(
                document.get(field_name) is not None
                for field_name in (
                    "producer_receipt_id",
                    "review_receipt_id",
                    "adjudication_receipt_id",
                    "dossier_path",
                )
            )
            or document.get("updated_at") is not None
        ):
            errors.append("not-started style freeze must not contain approval fields")
    if status == "frozen":
        if not pilot_report.get("complete"):
            errors.append("style freeze requires a complete representative pilot")
        for field_name, artifact_path in hash_paths.items():
            current_hash = sha256_bytes(artifact_path.read_bytes())
            if document.get(field_name) != current_hash:
                errors.append(f"style-freeze.json {field_name} is stale")
        adjudication_row = receipts.get("by_id", {}).get(
            document.get("adjudication_receipt_id"), {}
        )
        not_before = adjudication_row.get("_created_at_datetime")
        errors.extend(
            _evidence_timestamp_errors(
                document.get("updated_at"),
                label="frozen style updated_at",
                not_before=(
                    not_before if isinstance(not_before, datetime) else None
                ),
            )
        )
    return {
        "valid": not errors,
        "status": status,
        "has_work": has_work,
        "complete": bool(status == "frozen" and not errors),
        "producer_receipt_present": receipt_report["producer_receipt_present"],
        "review_receipt_present": receipt_report["review_receipt_present"],
        "adjudication_receipt_present": receipt_report[
            "adjudication_receipt_present"
        ],
        "receipt_chain_accepted": receipt_report["receipt_chain_accepted"],
        "errors": errors,
    }


def validate_milestone_contract(
    path: Path = MILESTONE_CONTRACT_PATH,
) -> dict[str, Any]:
    document = load_json(path)
    expected_top_keys = {
        "schema_version",
        "plan_id",
        "definition_status",
        "adopted_at",
        "status_policy",
        "formal_translation_entry",
        "milestones",
    }
    if set(document) != expected_top_keys:
        raise PipelineError(
            "milestones.json top-level keys mismatch; "
            f"missing={sorted(expected_top_keys - set(document))}, "
            f"unknown={sorted(set(document) - expected_top_keys)}"
        )
    if document["schema_version"] != 1:
        raise PipelineError("milestones.json schema_version must be 1")
    if document["plan_id"] != "immortal-defiance-translation-milestones-v1":
        raise PipelineError("milestones.json plan_id is not the adopted plan")
    if document["definition_status"] != "accepted":
        raise PipelineError("milestones.json definition_status must be accepted")
    try:
        datetime.strptime(document["adopted_at"], "%Y-%m-%d")
    except (TypeError, ValueError) as exc:
        raise PipelineError("milestones.json adopted_at must be YYYY-MM-DD") from exc
    if document["status_policy"] != "computed-from-artifacts":
        raise PipelineError("milestones.json status_policy must be computed-from-artifacts")
    if document["formal_translation_entry"] != "M4":
        raise PipelineError("milestones.json formal_translation_entry must be M4")
    milestones = document["milestones"]
    if not isinstance(milestones, list):
        raise PipelineError("milestones.json milestones must be an array")
    milestone_keys = {
        "milestone_id",
        "title_zh",
        "depends_on",
        "machine_profile",
        "decision_names",
        "lock_groups",
        "progress_profile",
        "deliverables",
        "exit_criteria",
    }
    expected_dependencies = {
        "M0": [],
        "M1": ["M0"],
        "M2": ["M0"],
        "M3": ["M1", "M2"],
        "M4": ["M3"],
        "M5": ["M4"],
        "M6": ["M5"],
        "M7": ["M6"],
    }
    expected_machine_profiles = {
        "M0": "foundation-integrity-v1",
        "M1": "zh-alignment-final-v1",
        "M2": "zh-nomenclature-n0-n1-final-v1",
        "M3": "en-naming-n2-n4-final-v1",
        "M4": "pretranslation-release-v1",
        "M5": "en-full-draft-final-v1",
        "M6": "en-bilingual-approval-final-v1",
        "M7": "local-master-freeze-v1",
    }
    expected_progress_profiles = {
        "M0": "foundation-checks-v1",
        "M1": "alignment-scopes-v1",
        "M2": "nomenclature-inventory-v1",
        "M3": "naming-renderings-v1",
        "M4": "pilot-matrix-v1",
        "M5": "draft-source-units-v1",
        "M6": "approved-source-units-v1",
        "M7": "master-checklist-v1",
    }
    expected_decisions = {
        "M0": [
            "local_source_structure_policy_accepted",
            "target_language_confirmed",
            "intended_use_confirmed",
        ],
        "M1": ["full_text_alignment_completed"],
        "M2": ["chinese_nomenclature_research_completed"],
        "M3": ["english_naming_system_approved"],
        "M4": ["pilot_translation_approved", "style_guide_frozen"],
        "M5": ["full_draft_accepted"],
        "M6": ["bilingual_edit_approved"],
        "M7": ["local_master_accepted"],
    }
    owners: dict[str, dict[str, Any]] = {}
    for index, milestone in enumerate(milestones, start=1):
        prefix = f"milestones.json milestone {index}"
        if not isinstance(milestone, dict) or set(milestone) != milestone_keys:
            raise PipelineError(f"{prefix}: keys mismatch")
        milestone_id = milestone["milestone_id"]
        if milestone_id in owners:
            raise PipelineError(f"{prefix}: duplicate milestone_id {milestone_id}")
        owners[milestone_id] = milestone
        if milestone_id not in MILESTONE_IDS:
            raise PipelineError(f"{prefix}: unknown milestone_id {milestone_id!r}")
        if milestone["depends_on"] != expected_dependencies[milestone_id]:
            raise PipelineError(f"{prefix}: dependencies differ from the adopted DAG")
        v2_m2 = milestone_id == "M2" and milestone["machine_profile"] == "zh-nomenclature-external-screening-final-v2" and milestone["progress_profile"] == "nomenclature-input-dispositions-v2"
        if not v2_m2 and milestone["machine_profile"] != expected_machine_profiles[milestone_id]:
            raise PipelineError(f"{prefix}: unsupported machine_profile")
        if not v2_m2 and milestone["progress_profile"] != expected_progress_profiles[milestone_id]:
            raise PipelineError(f"{prefix}: unsupported progress_profile")
        if milestone["decision_names"] != expected_decisions[milestone_id]:
            raise PipelineError(f"{prefix}: decision_names differ from the adopted contract")
        if milestone["lock_groups"] != expected_decisions[milestone_id]:
            raise PipelineError(f"{prefix}: lock_groups must match decision_names")
        for field_name in ("title_zh",):
            if not isinstance(milestone[field_name], str) or not milestone[field_name].strip():
                raise PipelineError(f"{prefix}: {field_name} is required")
        for field_name in ("deliverables", "exit_criteria"):
            values = milestone[field_name]
            if not isinstance(values, list) or not values or not all(
                isinstance(value, str) and value.strip() for value in values
            ):
                raise PipelineError(f"{prefix}: {field_name} must be non-empty strings")
    if tuple(owners) != MILESTONE_IDS:
        raise PipelineError(
            f"milestones.json must contain exactly {list(MILESTONE_IDS)} in order"
        )
    return document


def validate_translation_volume_plan(corpus: Corpus) -> dict[str, Any]:
    header = TRANSLATION_VOLUME_PLAN_HEADER
    errors: list[str] = []
    try:
        with TRANSLATION_VOLUME_PLAN_PATH.open(
            "r", encoding="utf-8", newline=""
        ) as handle:
            raw_rows = list(csv.reader(handle, delimiter="\t"))
    except FileNotFoundError:
        return {"valid": False, "rows": [], "errors": ["translation volume plan is missing"]}
    if not raw_rows or tuple(raw_rows[0]) != header:
        return {"valid": False, "rows": [], "errors": ["translation volume plan header mismatch"]}
    units_by_volume: defaultdict[str, list[SourceUnit]] = defaultdict(list)
    paragraphs_by_unit = Counter(
        paragraph.source_unit_id for paragraph in corpus.paragraphs
    )
    for unit in corpus.units:
        units_by_volume[unit.volume_id].append(unit)
    rows: list[dict[str, Any]] = []
    for row_number, values in enumerate(raw_rows[1:], start=2):
        prefix = f"translation-volume-plan.tsv:{row_number}"
        if len(values) != len(header):
            errors.append(f"{prefix}: expected {len(header)} fields")
            continue
        raw = dict(zip(header, values, strict=True))
        volume_id = raw["volume_id"]
        units = units_by_volume.get(volume_id, [])
        try:
            row = {
                **raw,
                "expected_units": int(raw["expected_units"]),
                "expected_paragraphs": int(raw["expected_paragraphs"]),
                "zh_characters_reference": int(raw["zh_characters_reference"]),
                "delivery_order": int(raw["delivery_order"]),
            }
        except ValueError:
            errors.append(f"{prefix}: numeric fields must be integers")
            continue
        expected_order = len(rows) + 1
        expected_volume = f"V{expected_order:02d}"
        if volume_id != expected_volume or row["delivery_order"] != expected_order:
            errors.append(f"{prefix}: volume/order differs from the locked sequence")
        if raw["checkpoint_id"] != f"TR-{volume_id}":
            errors.append(f"{prefix}: checkpoint_id must be TR-{volume_id}")
        if not units:
            errors.append(f"{prefix}: unknown volume_id {volume_id}")
        else:
            actual = {
                "first_source_unit": units[0].source_unit_id,
                "last_source_unit": units[-1].source_unit_id,
                "expected_units": len(units),
                "expected_paragraphs": sum(
                    paragraphs_by_unit[unit.source_unit_id] for unit in units
                ),
                "zh_characters_reference": sum(unit.character_count for unit in units),
            }
            for field_name, actual_value in actual.items():
                if row[field_name] != actual_value:
                    errors.append(
                        f"{prefix}: {field_name} expected {actual_value!r}, got {row[field_name]!r}"
                    )
        row["source_unit_ids"] = [unit.source_unit_id for unit in units]
        rows.append(row)
    if len(rows) != 13:
        errors.append(f"translation volume plan must contain 13 rows, found {len(rows)}")
    return {"valid": not errors, "rows": rows, "errors": errors}


def translation_work_package_scopes(
    volume_plan: dict[str, Any], metadata_source: dict[str, Any]
) -> list[dict[str, Any]]:
    """Derive literary work-package membership from the validated source plan."""
    scopes = [
        {
            "scope_id": row["checkpoint_id"],
            "kind": "volume",
            "volume_id": row["volume_id"],
            "source_unit_ids": list(row["source_unit_ids"]),
        }
        for row in volume_plan.get("rows", [])
    ]
    scopes.append(
        {
            "scope_id": "TR-META",
            "kind": "metadata",
            "metadata_source_ids": [
                item["source_id"] for item in metadata_source.get("items", [])
            ],
        }
    )
    return scopes


def translation_receipt_upper_bound(package_count: int) -> dict[str, int]:
    """Return the maximum M5/M6 receipt footprint for a derived package count."""
    if package_count < 0:
        raise PipelineError("translation package count cannot be negative")
    return {
        "m5_package_producers": package_count,
        "m6_package_three_task_chains": package_count * 3,
        "m5_m6_project_acceptance_chains": 6,
        "total": package_count * 4 + 6,
    }


def translation_work_package_subject_sha256(
    *, milestone_id: str, scope: dict[str, Any], documents: Sequence[dict[str, Any]]
) -> str:
    """Hash one continuous literary package without its receipt bookkeeping."""
    if milestone_id not in {"M5", "M6"}:
        raise PipelineError(f"unsupported translation work-package stage {milestone_id!r}")
    membership = {
        key: value
        for key, value in scope.items()
        if key in {
            "scope_id",
            "kind",
            "volume_id",
            "source_unit_ids",
            "metadata_source_ids",
        }
    }
    return canonical_payload_sha256(
        {
            "milestone_id": milestone_id,
            "scope": membership,
            "target_documents": [
                governed_subject_payload(document) for document in documents
            ],
        }
    )


def _translation_package_content_state(
    scope: dict[str, Any],
    translation_report: dict[str, Any],
    metadata_report: dict[str, Any],
) -> dict[str, bool]:
    if scope["kind"] == "metadata":
        base = bool(
            metadata_report.get("present")
            and metadata_report.get("complete_source_coverage")
            and metadata_report.get("empty_english_segments") == 0
        )
        status = metadata_report.get("status")
        return {
            "draft_complete": bool(base and status in {"draft", "review", "approved"}),
            "review_complete": bool(base and status in {"review", "approved"}),
            "approved_complete": bool(base and status == "approved"),
        }
    summaries = {
        row.get("source_unit_id"): row
        for row in translation_report.get("files", [])
        if isinstance(row, dict)
    }
    rows = [summaries.get(source_id) for source_id in scope["source_unit_ids"]]

    def complete_for(statuses: set[str]) -> bool:
        return bool(rows) and all(
            row
            and row.get("status") in statuses
            and row.get("complete_source_coverage")
            and row.get("empty_english_segments") == 0
            and row.get("title_translated")
            for row in rows
        )

    return {
        "draft_complete": complete_for({"draft", "review", "approved"}),
        "review_complete": complete_for({"review", "approved"}),
        "approved_complete": complete_for({"approved"}),
    }


def validate_translation_work_packages(
    corpus: Corpus,
    volume_plan: dict[str, Any],
    metadata_source: dict[str, Any],
    translation_report: dict[str, Any],
    metadata_report: dict[str, Any],
    *,
    path: Path = TRANSLATION_WORK_PACKAGES_PATH,
    translation_dir: Path = TRANSLATION_DIR,
    metadata_path: Path = METADATA_TRANSLATION_PATH,
    m5_historical: bool = False,
) -> dict[str, Any]:
    """Validate volume-level M5 production and M6 literary review chains.

    Source-unit JSON remains the exact alignment ledger.  Receipts belong to
    the continuous volume (or metadata) artifact, so no source unit needs its
    own dossier or three-row governance chain.
    """
    del corpus  # Membership is already derived by the validated volume plan.
    expected_scopes = translation_work_package_scopes(volume_plan, metadata_source)
    expected_by_id = {scope["scope_id"]: scope for scope in expected_scopes}
    errors: list[str] = []
    if not path.exists():
        return {
            "valid": False,
            "present": False,
            "expected_packages": len(expected_scopes),
            "m5_produced_packages": 0,
            "m6_reviewed_packages": 0,
            "m6_approved_packages": 0,
            "m5_complete": False,
            "m6_complete": False,
            "receipt_upper_bound": translation_receipt_upper_bound(
                len(expected_scopes)
            ),
            "by_scope": {},
            "errors": [f"{path.name}: translation work-package control is missing"],
        }
    document = load_json(path)
    if set(document) != {"schema_version", "packages", "notes"}:
        errors.append(f"{path.name}: top-level keys mismatch")
    if document.get("schema_version") != 1:
        errors.append(f"{path.name}: schema_version must be 1")
    if not isinstance(document.get("notes"), str):
        errors.append(f"{path.name}: notes must be a string")
    package_rows = document.get("packages")
    if not isinstance(package_rows, list):
        errors.append(f"{path.name}: packages must be an array")
        package_rows = []
    actual_scope_ids = [
        row.get("scope_id") if isinstance(row, dict) else None for row in package_rows
    ]
    expected_scope_ids = [scope["scope_id"] for scope in expected_scopes]
    if actual_scope_ids != expected_scope_ids:
        errors.append(
            f"{path.name}: package scopes/order must be derived from the volume plan "
            f"plus TR-META; expected {expected_scope_ids}, got {actual_scope_ids}"
        )

    target_documents: dict[str, dict[str, Any]] = {}
    for unit_path in sorted(translation_dir.glob("*.json")):
        try:
            value = load_json(unit_path)
        except PipelineError:
            continue
        source_unit_id = value.get("source_unit_id")
        if isinstance(source_unit_id, str):
            target_documents[source_unit_id] = value
    metadata_document: dict[str, Any] | None = None
    if metadata_path.exists():
        try:
            candidate = load_json(metadata_path)
            if isinstance(candidate, dict):
                metadata_document = candidate
        except PipelineError:
            pass

    receipts = validate_task_receipts()
    if not receipts["valid"]:
        errors.extend(
            f"Codex task receipts: {message}" for message in receipts["errors"]
        )
    stage_keys = {
        "status",
        "producer_receipt_id",
        "review_receipt_id",
        "adjudication_receipt_id",
        "dossier_path",
        "updated_at",
        "notes",
    }
    by_scope: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(package_rows, start=1):
        prefix = f"{path.name} package {index}"
        if not isinstance(row, dict):
            errors.append(f"{prefix}: must be an object")
            continue
        if set(row) != {"scope_id", "kind", "m5", "m6", "notes"}:
            errors.append(f"{prefix}: keys mismatch")
        scope_id = row.get("scope_id")
        scope = expected_by_id.get(scope_id) if isinstance(scope_id, str) else None
        if scope is None:
            errors.append(f"{prefix}: unknown scope_id {scope_id!r}")
            continue
        if row.get("kind") != scope["kind"]:
            errors.append(f"{prefix}: kind must be {scope['kind']}")
        if not isinstance(row.get("notes"), str):
            errors.append(f"{prefix}: notes must be a string")
        content = _translation_package_content_state(
            scope, translation_report, metadata_report
        )
        if scope["kind"] == "metadata":
            documents = [metadata_document] if metadata_document is not None else []
        else:
            documents = [
                target_documents[source_id]
                for source_id in scope["source_unit_ids"]
                if source_id in target_documents
            ]
        expected_document_count = (
            1 if scope["kind"] == "metadata" else len(scope["source_unit_ids"])
        )
        subject_by_stage = {
            milestone_id: (
                translation_work_package_subject_sha256(
                    milestone_id=milestone_id,
                    scope=scope,
                    documents=documents,
                )
                if len(documents) == expected_document_count
                else None
            )
            for milestone_id in ("M5", "M6")
        }
        stage_reports: dict[str, dict[str, Any]] = {}
        for milestone_id, field_name in (("M5", "m5"), ("M6", "m6")):
            stage = row.get(field_name)
            stage_prefix = f"{prefix}.{field_name}"
            if not isinstance(stage, dict) or set(stage) != stage_keys:
                errors.append(f"{stage_prefix}: keys mismatch")
                stage_reports[field_name] = {"valid": False}
                continue
            status = stage.get("status")
            allowed_statuses = (
                {"not-started", "produced", "stale"}
                if milestone_id == "M5"
                else {"not-started", "in-review", "approved", "stale"}
            )
            if status not in allowed_statuses:
                errors.append(f"{stage_prefix}: invalid status {status!r}")
            if not isinstance(stage.get("notes"), str):
                errors.append(f"{stage_prefix}: notes must be a string")
            updated_at = stage.get("updated_at")
            if updated_at is not None and not _is_timezone_aware_iso8601(updated_at):
                errors.append(f"{stage_prefix}: updated_at must be timezone-aware ISO-8601")
            evidence_fields = (
                "producer_receipt_id",
                "review_receipt_id",
                "adjudication_receipt_id",
                "dossier_path",
                "updated_at",
            )
            if status == "not-started" and any(
                stage.get(name) is not None for name in evidence_fields
            ):
                errors.append(f"{stage_prefix}: not-started must not contain evidence")
            if milestone_id == "M5" and any(
                stage.get(name) is not None
                for name in ("review_receipt_id", "adjudication_receipt_id")
            ):
                errors.append(
                    f"{stage_prefix}: M5 work packages use one producer receipt; "
                    "review and adjudication belong to the PROJECT acceptance chain"
                )
            active = status in ({"produced"} if milestone_id == "M5" else {"in-review", "approved"})
            required_content = (
                (content["draft_complete"] or m5_historical)
                if milestone_id == "M5"
                else (
                    content["approved_complete"]
                    if status == "approved"
                    else content["review_complete"]
                )
            )
            if active and not required_content:
                errors.append(
                    f"{stage_prefix}: status {status} requires complete package target content"
                )
            receipt_report = validate_codex_artifact_receipts(
                stage,
                receipts,
                stage=milestone_id,
                scope_id=scope_id,
                producer_required=active,
                review_required=bool(milestone_id == "M6" and status == "approved"),
                acceptance_required=bool(milestone_id == "M6" and status == "approved"),
                validate_references=status != "stale",
                subject_sha256=(
                    None
                    if milestone_id == "M5" and m5_historical
                    else subject_by_stage[milestone_id]
                ),
            )
            errors.extend(
                f"{stage_prefix}: {message}" for message in receipt_report["errors"]
            )
            stage_reports[field_name] = {
                **receipt_report,
                "status": status,
                "content_complete": required_content,
            }
        m5 = stage_reports.get("m5", {})
        m6 = stage_reports.get("m6", {})
        by_scope[scope_id] = {
            "scope_id": scope_id,
            "kind": scope["kind"],
            "m5_produced": bool(
                m5.get("valid")
                and m5.get("status") == "produced"
                and m5.get("producer_receipt_present")
                and (content["draft_complete"] or m5_historical)
            ),
            "m6_reviewed": bool(
                m6.get("valid")
                and m6.get("status") in {"in-review", "approved"}
                and m6.get("review_receipt_present")
                and content["review_complete"]
            ),
            "m6_approved": bool(
                m6.get("valid")
                and m6.get("status") == "approved"
                and m6.get("receipt_chain_accepted")
                and content["approved_complete"]
            ),
        }
    expected_count = len(expected_scopes)
    m5_count = sum(value["m5_produced"] for value in by_scope.values())
    m6_reviewed_count = sum(value["m6_reviewed"] for value in by_scope.values())
    m6_count = sum(value["m6_approved"] for value in by_scope.values())
    return {
        "valid": not errors,
        "present": True,
        "expected_packages": expected_count,
        "m5_produced_packages": m5_count,
        "m6_reviewed_packages": m6_reviewed_count,
        "m6_approved_packages": m6_count,
        "m5_complete": bool(m5_count == expected_count and not errors),
        "m6_complete": bool(m6_count == expected_count and not errors),
        "receipt_upper_bound": translation_receipt_upper_bound(expected_count),
        "by_scope": by_scope,
        "errors": errors,
    }


def translation_snapshot_sha256() -> str:
    paths = [
        ALIGNMENT_STATUS_PATH,
        ROOT / "data" / "editorial" / "translation-work-packages.json",
        METADATA_TRANSLATION_PATH,
    ]
    paths.extend(sorted(TRANSLATION_DIR.glob("*.json")))
    digest = hashlib.sha256()
    for path in paths:
        relative = path.relative_to(ROOT).as_posix()
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes() if path.exists() else b"<missing>")
        digest.update(b"\0")
    return digest.hexdigest().upper()


def _target_tree_paths(corpus: Corpus) -> list[Path]:
    return [
        ALIGNMENT_STATUS_PATH,
        TRANSLATION_ISSUES_PATH,
        ROOT / "data" / "editorial" / "translation-work-packages.json",
        METADATA_TRANSLATION_PATH,
        *(TRANSLATION_DIR / f"{unit.source_unit_id}.json" for unit in corpus.units),
    ]


def _target_tree_entries(corpus: Corpus) -> list[dict[str, str | None]]:
    return [
        {
            "path": path.relative_to(ROOT).as_posix(),
            "sha256": sha256_bytes(path.read_bytes()) if path.exists() else None,
        }
        for path in _target_tree_paths(corpus)
    ]


def _target_tree_digest(entries: Sequence[dict[str, Any]]) -> str:
    canonical = sorted(
        ({"path": row["path"], "sha256": row["sha256"]} for row in entries),
        key=lambda row: row["path"],
    )
    return sha256_text(
        json.dumps(
            canonical,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
    )


def _stage_machine_facts(
    *,
    quality_profile: str,
    corpus: Corpus,
    translation_report: dict[str, Any],
    metadata_report: dict[str, Any],
    translation_issues: dict[str, Any],
) -> dict[str, bool]:
    unit_rows = translation_report.get("files", [])
    if not isinstance(unit_rows, list):
        unit_rows = []
    draft_complete = sum(
        bool(
            isinstance(row, dict)
            and row.get("status") in {"draft", "review", "approved"}
            and row.get("complete_source_coverage")
            and row.get("empty_english_segments") == 0
            and row.get("title_translated")
        )
        for row in unit_rows
    )
    approved = sum(
        bool(
            isinstance(row, dict)
            and row.get("status") == "approved"
            and row.get("complete_source_coverage")
            and row.get("empty_english_segments") == 0
            and row.get("title_translated")
        )
        for row in unit_rows
    )
    work_packages = translation_report.get("work_packages", {})
    if quality_profile == "full-draft-v1":
        return {
            "translation_qa_valid": bool(translation_report.get("valid")),
            "translation_issue_ledger_valid": bool(translation_issues.get("valid")),
            "all_source_units_have_complete_drafts": draft_complete
            == len(corpus.units),
            "all_m5_work_packages_produced": bool(
                work_packages.get("m5_complete")
            ),
            "metadata_draft_complete": bool(
                metadata_report.get("present")
                and metadata_report.get("status") in {"draft", "review", "approved"}
                and metadata_report.get("complete_source_coverage")
                and metadata_report.get("empty_english_segments") == 0
            ),
        }
    if quality_profile == "bilingual-approved-v1":
        return {
            "translation_qa_valid": bool(translation_report.get("valid")),
            "all_source_units_approved": approved == len(corpus.units),
            "all_m6_work_packages_approved": bool(
                work_packages.get("m6_complete")
            ),
            "metadata_approved": bool(
                metadata_report.get("present")
                and metadata_report.get("status") == "approved"
                and metadata_report.get("complete_source_coverage")
                and metadata_report.get("empty_english_segments") == 0
            ),
            "translation_issue_ledger_valid": bool(translation_issues.get("valid")),
            "no_unresolved_high_severity_translation_issues": (
                translation_issues.get("unresolved_high_severity_count") == 0
            ),
        }
    raise PipelineError(f"unsupported target-stage quality profile: {quality_profile}")


def validate_target_stage_snapshot(
    path: Path,
    *,
    milestone_id: str,
    quality_profile: str,
    corpus: Corpus,
    critical_sha256: str,
    upstream_acceptance_digest: str,
    current_machine_facts: dict[str, Any],
    historical_acceptance: bool,
    volume_plan: dict[str, Any] | None = None,
) -> dict[str, Any]:
    document = load_json(path)
    label = path.name
    expected_keys = {
        "schema_version",
        "milestone_id",
        "quality_profile",
        "status",
        "source_critical_sha256",
        "upstream_acceptance_digest",
        "translation_snapshot_sha256",
        "archive_path",
        "archive_sha256",
        "file_count",
        "files",
        "machine_facts",
        "captured_at",
        "notes",
    }
    errors: list[str] = []
    if set(document) != expected_keys:
        errors.append(f"{label} keys mismatch")
    if document.get("schema_version") != 1:
        errors.append(f"{label} schema_version must be 1")
    if document.get("milestone_id") != milestone_id:
        errors.append(f"{label} milestone_id must be {milestone_id}")
    if document.get("quality_profile") != quality_profile:
        errors.append(f"{label} quality_profile must be {quality_profile}")
    status = document.get("status")
    if status not in {"not-started", "frozen"}:
        errors.append(f"{label} status must be not-started or frozen")
    if not isinstance(document.get("notes"), str):
        errors.append(f"{label} notes must be a string")
    if not isinstance(document.get("file_count"), int) or document.get("file_count") < 0:
        errors.append(f"{label} file_count must be a non-negative integer")
    files = document.get("files")
    if not isinstance(files, list):
        errors.append(f"{label} files must be an array")
        files = []
    if not isinstance(document.get("machine_facts"), dict):
        errors.append(f"{label} machine_facts must be an object")
    for field_name in (
        "source_critical_sha256",
        "upstream_acceptance_digest",
        "translation_snapshot_sha256",
        "archive_sha256",
    ):
        value = document.get(field_name)
        if value is not None and (
            not isinstance(value, str) or not re.fullmatch(r"[A-F0-9]{64}", value)
        ):
            errors.append(f"{label} {field_name} must be null or SHA-256")
    normalized_files: list[dict[str, str]] = []
    seen_paths: set[str] = set()
    for index, row in enumerate(files, start=1):
        prefix = f"{label} file {index}"
        if not isinstance(row, dict) or set(row) != {"path", "sha256"}:
            errors.append(f"{prefix}: must contain exactly path and sha256")
            continue
        path_value = row.get("path")
        digest = row.get("sha256")
        if not isinstance(path_value, str) or not path_value or Path(path_value).is_absolute():
            errors.append(f"{prefix}: path must be relative")
            continue
        resolved = (ROOT / path_value).resolve()
        try:
            resolved.relative_to(ROOT.resolve())
        except ValueError:
            errors.append(f"{prefix}: path escapes the workspace")
            continue
        if path_value in seen_paths:
            errors.append(f"{prefix}: duplicate path {path_value}")
        seen_paths.add(path_value)
        if not isinstance(digest, str) or not re.fullmatch(r"[A-F0-9]{64}", digest):
            errors.append(f"{prefix}: invalid SHA-256")
            continue
        normalized_files.append({"path": path_value, "sha256": digest})
    normalized_files.sort(key=lambda row: row["path"])
    has_work = bool(
        status != "not-started"
        or document.get("source_critical_sha256") is not None
        or document.get("upstream_acceptance_digest") is not None
        or document.get("translation_snapshot_sha256") is not None
        or document.get("archive_path") is not None
        or document.get("archive_sha256") is not None
        or document.get("file_count")
        or files
        or document.get("machine_facts")
        or document.get("captured_at") is not None
    )
    if status == "not-started" and has_work:
        errors.append(f"{label} not-started snapshot must not contain evidence")
    snapshot_digest = _target_tree_digest(normalized_files) if normalized_files else None
    if status == "frozen":
        archive_path = (
            M5_TARGET_ARCHIVE_PATH if milestone_id == "M5" else M6_TARGET_ARCHIVE_PATH
        )
        archive_relative = archive_path.relative_to(ROOT).as_posix()
        expected_paths = {
            path.relative_to(ROOT).as_posix() for path in _target_tree_paths(corpus)
        }
        if seen_paths != expected_paths:
            errors.append(
                f"{label} must contain exactly status.tsv, the work-package control, "
                f"metadata.json, all {len(corpus.units)} source-unit translation files, "
                "and the target issue ledger"
            )
        if document.get("file_count") != len(expected_paths):
            errors.append(f"{label} file_count differs from the required target tree")
        if document.get("translation_snapshot_sha256") != snapshot_digest:
            errors.append(f"{label} translation_snapshot_sha256 is internally inconsistent")
        if document.get("archive_path") != archive_relative:
            errors.append(f"{label} archive_path must be {archive_relative}")
        actual_archive_sha256 = (
            sha256_bytes(archive_path.read_bytes()) if archive_path.exists() else None
        )
        if document.get("archive_sha256") != actual_archive_sha256:
            errors.append(f"{label} archive is missing or its SHA-256 has drifted")
        if document.get("source_critical_sha256") != critical_sha256:
            errors.append(f"{label} source_critical_sha256 is stale")
        if document.get("upstream_acceptance_digest") != upstream_acceptance_digest:
            errors.append(f"{label} upstream acceptance has drifted")
        if not _is_timezone_aware_iso8601(document.get("captured_at")):
            errors.append(f"{label} frozen snapshot requires timezone-aware captured_at")
        if set(document.get("machine_facts", {})) != set(current_machine_facts):
            errors.append(f"{label} machine_facts keys differ from the quality profile")
        elif not all(bool(value) for value in document["machine_facts"].values()):
            errors.append(f"{label} frozen machine_facts must all pass")
        archive_members: list[str] = []
        if archive_path.exists():
            try:
                with zipfile.ZipFile(archive_path, "r") as archive:
                    archive_members = [info.filename for info in archive.infolist()]
                    if len(archive_members) != len(set(archive_members)):
                        errors.append(f"{label} archive contains duplicate paths")
                    if set(archive_members) != expected_paths:
                        errors.append(
                            f"{label} archive paths differ from the exact target tree"
                        )
                    snapshot_by_path = {
                        row["path"]: row["sha256"] for row in normalized_files
                    }
                    for member in archive_members:
                        if member in snapshot_by_path and sha256_bytes(
                            archive.read(member)
                        ) != snapshot_by_path[member]:
                            errors.append(
                                f"{label} archive member hash differs: {member}"
                            )
            except (OSError, zipfile.BadZipFile) as exc:
                errors.append(f"{label} archive cannot be read: {exc}")
        if not historical_acceptance:
            current_entries = _target_tree_entries(corpus)
            if any(row["sha256"] is None for row in current_entries):
                errors.append(f"{label} cannot freeze a target tree with missing files")
            elif normalized_files != sorted(
                current_entries, key=lambda row: str(row["path"])
            ):
                errors.append(f"{label} no longer matches the current target tree")
            if document.get("machine_facts") != current_machine_facts:
                errors.append(f"{label} machine_facts do not match current QA")
        elif archive_path.exists() and set(archive_members) == expected_paths:
            try:
                with tempfile.TemporaryDirectory() as temp_name:
                    replay_root = Path(temp_name)
                    with zipfile.ZipFile(archive_path, "r") as archive:
                        archive.extractall(replay_root)
                    replay_translation = validate_translation_units(
                        corpus,
                        translation_dir=replay_root / "translation" / "en" / "units",
                        status_path=replay_root / "data" / "alignment" / "status.tsv",
                        pilot_entry_authorized=True,
                        formal_entry_authorized=True,
                    )
                    replay_metadata = validate_metadata_translation(
                        build_metadata_source(corpus),
                        translation_path=replay_root
                        / "translation"
                        / "en"
                        / "metadata.json",
                        pilot_entry_authorized=True,
                        formal_entry_authorized=True,
                    )
                    replay_plan = volume_plan
                    if replay_plan is None:
                        units_by_volume: defaultdict[str, list[str]] = defaultdict(list)
                        for unit in corpus.units:
                            units_by_volume[unit.volume_id].append(unit.source_unit_id)
                        replay_plan = {
                            "rows": [
                                {
                                    "checkpoint_id": f"TR-{volume_id}",
                                    "volume_id": volume_id,
                                    "source_unit_ids": source_ids,
                                }
                                for volume_id, source_ids in units_by_volume.items()
                            ]
                        }
                    replay_packages = validate_translation_work_packages(
                        corpus,
                        replay_plan,
                        build_metadata_source(corpus),
                        replay_translation,
                        replay_metadata,
                        path=replay_root
                        / "data"
                        / "editorial"
                        / "translation-work-packages.json",
                        translation_dir=replay_root / "translation" / "en" / "units",
                        metadata_path=replay_root
                        / "translation"
                        / "en"
                        / "metadata.json",
                        m5_historical=milestone_id == "M6",
                    )
                    replay_translation["metadata"] = replay_metadata
                    replay_translation["work_packages"] = replay_packages
                    replay_translation["valid"] = bool(
                        replay_translation.get("valid")
                        and replay_metadata.get("valid")
                        and replay_packages.get("valid")
                    )
                    replay_issues = validate_translation_issues(
                        corpus,
                        issues_path=replay_root
                        / "data"
                        / "editorial"
                        / "translation-issues.tsv",
                        translation_dir=replay_root
                        / "translation"
                        / "en"
                        / "units",
                        metadata_path=replay_root
                        / "translation"
                        / "en"
                        / "metadata.json",
                    )
                    replay_facts = _stage_machine_facts(
                        quality_profile=quality_profile,
                        corpus=corpus,
                        translation_report=replay_translation,
                        metadata_report=replay_metadata,
                        translation_issues=replay_issues,
                    )
                    if document.get("machine_facts") != replay_facts:
                        errors.append(
                            f"{label} archived target tree does not replay the frozen quality profile"
                        )
            except (OSError, zipfile.BadZipFile, PipelineError) as exc:
                errors.append(f"{label} archived quality profile cannot be replayed: {exc}")
    return {
        "valid": not errors,
        "status": status,
        "has_work": has_work,
        "complete": bool(status == "frozen" and not errors),
        "translation_snapshot_sha256": snapshot_digest,
        "machine_facts": (
            document.get("machine_facts", {})
            if isinstance(document.get("machine_facts"), dict)
            else {}
        ),
        "errors": errors,
    }


def validate_editorial_decisions(gate_document: dict[str, Any]) -> dict[str, bool]:
    expected_top_keys = {
        "schema_version",
        "editorial_decisions",
        "artifact_locks",
        "notes",
    }
    if set(gate_document) != expected_top_keys:
        raise PipelineError(
            "gate.json top-level keys mismatch; "
            f"missing={sorted(expected_top_keys - set(gate_document))}, "
            f"unknown={sorted(set(gate_document) - expected_top_keys)}"
        )
    if gate_document.get("schema_version") != 1:
        raise PipelineError("gate.json schema_version must be 1")
    if not isinstance(gate_document.get("notes"), str):
        raise PipelineError("gate.json notes must be a string")
    decisions = gate_document.get("editorial_decisions")
    if not isinstance(decisions, dict):
        raise PipelineError("gate.json editorial_decisions must be an object")
    missing_decisions = sorted(set(REQUIRED_EDITORIAL_DECISIONS) - set(decisions))
    unknown_decisions = sorted(set(decisions) - set(REQUIRED_EDITORIAL_DECISIONS))
    if missing_decisions or unknown_decisions:
        raise PipelineError(
            "gate.json decision keys mismatch; "
            f"missing={missing_decisions}, unknown={unknown_decisions}"
        )
    non_boolean = sorted(
        name for name, value in decisions.items() if not isinstance(value, bool)
    )
    if non_boolean:
        raise PipelineError(f"gate.json decisions must be booleans: {non_boolean}")
    return decisions


def _validate_artifact_locks(
    gate_document: dict[str, Any],
    decisions: dict[str, bool],
    *,
    decision_names: Sequence[str],
    required_paths: dict[str, set[str]],
    document_label: str,
) -> dict[str, Any]:
    lock_groups = gate_document.get("artifact_locks")
    if not isinstance(lock_groups, dict):
        raise PipelineError(f"{document_label} artifact_locks must be an object")
    expected_names = set(decision_names)
    missing = sorted(expected_names - set(lock_groups))
    unknown = sorted(set(lock_groups) - expected_names)
    if missing or unknown:
        raise PipelineError(
            f"{document_label} artifact lock keys mismatch; "
            f"missing={missing}, unknown={unknown}"
        )
    verified: dict[str, bool] = {}
    states: dict[str, str] = {}
    details: dict[str, list[dict[str, Any]]] = {}
    for decision_name in decision_names:
        locks = lock_groups[decision_name]
        if not isinstance(locks, list):
            raise PipelineError(f"artifact_locks.{decision_name} must be an array")
        if decisions[decision_name] and not locks:
            verified[decision_name] = False
            states[decision_name] = "drifted"
            details[decision_name] = []
            continue
        group_valid = True
        group_details: list[dict[str, Any]] = []
        seen_paths: set[str] = set()
        for index, lock in enumerate(locks, start=1):
            if not isinstance(lock, dict) or set(lock) not in (
                {"path", "sha256"},
                {"path", "sha256", "projection"},
            ):
                raise PipelineError(
                    f"artifact_locks.{decision_name}[{index}] must contain path and sha256, "
                    "with only an optional registered projection"
                )
            path_value = lock["path"]
            expected_hash = lock["sha256"]
            if not isinstance(path_value, str) or not path_value or Path(path_value).is_absolute():
                raise PipelineError(
                    f"artifact_locks.{decision_name}[{index}] path must be relative"
                )
            if path_value in seen_paths:
                raise PipelineError(
                    f"artifact_locks.{decision_name} contains duplicate path {path_value}"
                )
            seen_paths.add(path_value)
            if not isinstance(expected_hash, str) or not re.fullmatch(
                r"[A-F0-9]{64}", expected_hash
            ):
                raise PipelineError(
                    f"artifact_locks.{decision_name}[{index}] has invalid SHA-256"
                )
            path = (ROOT / path_value).resolve()
            try:
                path.relative_to(ROOT.resolve())
            except ValueError as exc:
                raise PipelineError(
                    f"artifact lock escapes the workspace: {path_value}"
                ) from exc
            projection = lock.get("projection")
            if "projection" in lock and not (
                projection == TRANSLATION_VOLUME_PLAN_CONTRACT_PROJECTION
                and document_label == "gate.json"
                and decision_name == "local_source_structure_policy_accepted"
                and Path(path_value).as_posix()
                == "data/editorial/translation-volume-plan.tsv"
                and path == TRANSLATION_VOLUME_PLAN_PATH.resolve()
            ):
                raise PipelineError(
                    f"artifact_locks.{decision_name}[{index}] has an unsupported "
                    "projection for this artifact or decision"
                )
            actual_hash = None
            if path.exists():
                actual_hash = (
                    translation_volume_plan_contract_sha256(path)
                    if projection is not None
                    else sha256_bytes(path.read_bytes())
                )
            matches = actual_hash == expected_hash
            if not matches and document_label == "gate.json" and decision_name == "local_source_structure_policy_accepted" and path == MILESTONE_CONTRACT_PATH.resolve() and projection is None:
                try:
                    if validate_milestone_contract()["milestones"][2]["machine_profile"] == "zh-nomenclature-external-screening-final-v2":
                        try:
                            from scripts.m2_recovery_successor import m0_external_route_compatibility
                        except ModuleNotFoundError:
                            from m2_recovery_successor import m0_external_route_compatibility
                        m0_external_route_compatibility(sys.modules[__name__], None, validate_task_receipts())
                        compatibility = load_json(ROOT / "data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json")
                        matches = expected_hash == compatibility["before_milestones"]["sha256"]
                except (PipelineError, OSError, KeyError, ValueError):
                    matches = False
            group_valid = group_valid and matches
            group_details.append(
                {
                    "path": path_value,
                    "expected_sha256": expected_hash,
                    "actual_sha256": actual_hash,
                    "matches": matches,
                    **({"projection": projection} if projection is not None else {}),
                }
            )
        if decisions[decision_name]:
            normalized_seen = {Path(value).as_posix() for value in seen_paths}
            missing_semantic_locks = sorted(
                required_paths[decision_name] - normalized_seen
            )
            if missing_semantic_locks:
                group_valid = False
                group_details.extend(
                    {
                        "path": path_value,
                        "expected_sha256": None,
                        "actual_sha256": None,
                        "matches": False,
                        "reason": "required semantic artifact is not locked",
                    }
                    for path_value in missing_semantic_locks
                )
        verified[decision_name] = group_valid
        states[decision_name] = (
            "inactive"
            if not decisions[decision_name]
            else ("verified" if group_valid else "drifted")
        )
        details[decision_name] = group_details
    return {"verified": verified, "states": states, "details": details}


def validate_gate_artifact_locks(
    gate_document: dict[str, Any], decisions: dict[str, bool]
) -> dict[str, Any]:
    return _validate_artifact_locks(
        gate_document,
        decisions,
        decision_names=REQUIRED_EDITORIAL_DECISIONS,
        required_paths=DECISION_REQUIRED_LOCK_PATHS,
        document_label="gate.json",
    )


def validate_delivery_gate() -> dict[str, Any]:
    document = load_json(DELIVERY_GATE_PATH)
    expected_top_keys = {
        "schema_version",
        "editorial_decisions",
        "artifact_locks",
        "notes",
    }
    if set(document) != expected_top_keys:
        raise PipelineError(
            "delivery-gate.json top-level keys mismatch; "
            f"missing={sorted(expected_top_keys - set(document))}, "
            f"unknown={sorted(set(document) - expected_top_keys)}"
        )
    if document.get("schema_version") != 1:
        raise PipelineError("delivery-gate.json schema_version must be 1")
    if not isinstance(document.get("notes"), str):
        raise PipelineError("delivery-gate.json notes must be a string")
    decisions = document.get("editorial_decisions")
    expected_names = set(DELIVERY_EDITORIAL_DECISIONS)
    if not isinstance(decisions, dict):
        raise PipelineError(
            "delivery-gate.json editorial_decisions must be an object"
        )
    missing = sorted(expected_names - set(decisions))
    unknown = sorted(set(decisions) - expected_names)
    if missing or unknown:
        raise PipelineError(
            "delivery-gate.json decision keys mismatch; "
            f"missing={missing}, unknown={unknown}"
        )
    non_boolean = sorted(
        name for name, value in decisions.items() if not isinstance(value, bool)
    )
    if non_boolean:
        raise PipelineError(
            f"delivery-gate.json decisions must be booleans: {non_boolean}"
        )
    locks = _validate_artifact_locks(
        document,
        decisions,
        decision_names=DELIVERY_EDITORIAL_DECISIONS,
        required_paths=DELIVERY_REQUIRED_LOCK_PATHS,
        document_label="delivery-gate.json",
    )
    return {"decisions": decisions, "artifact_locks": locks}


def validate_delivery_approval(
    path: Path,
    *,
    entry_authorized: bool,
    machine_evidence_complete: bool,
    critical_sha256: str,
    translation_snapshot: str | None,
    historical_acceptance: bool = False,
) -> dict[str, Any]:
    """Validate a receipt-backed post-entry acceptance without trusting its status."""
    document = load_json(path)
    label = path.name
    stage_scope = {
        FULL_DRAFT_APPROVAL_PATH.name: ("M5", "PROJECT"),
        BILINGUAL_EDIT_APPROVAL_PATH.name: ("M6", "PROJECT"),
        BOOK_MASTER_APPROVAL_PATH.name: ("M7", "MASTER"),
    }.get(label)
    if stage_scope is None:
        raise PipelineError(f"unsupported delivery approval control: {path}")
    receipt_stage, receipt_scope = stage_scope
    expected_keys = {
        "schema_version",
        "status",
        "source_critical_sha256",
        "translation_snapshot_sha256",
        "producer_receipt_id",
        "review_receipt_id",
        "adjudication_receipt_id",
        "dossier_path",
        "updated_at",
        "notes",
    }
    errors: list[str] = []
    if set(document) != expected_keys:
        errors.append(
            f"{label} keys mismatch; missing={sorted(expected_keys - set(document))}, "
            f"unknown={sorted(set(document) - expected_keys)}"
        )
    if document.get("schema_version") != 1:
        errors.append(f"{label} schema_version must be 1")
    status = document.get("status")
    if status not in {"not-started", "in-review", "approved", "stale"}:
        errors.append(f"{label} invalid status {status!r}")
    if not isinstance(document.get("notes"), str):
        errors.append(f"{label} notes must be a string")
    for field_name in ("source_critical_sha256", "translation_snapshot_sha256"):
        value = document.get(field_name)
        if value is not None and (
            not isinstance(value, str) or not re.fullmatch(r"[A-F0-9]{64}", value)
        ):
            errors.append(f"{label} {field_name} must be null or SHA-256")
    has_work = bool(
        status != "not-started"
        or document.get("source_critical_sha256") is not None
        or document.get("translation_snapshot_sha256") is not None
        or any(
            document.get(field_name) is not None
            for field_name in (
                "producer_receipt_id",
                "review_receipt_id",
                "adjudication_receipt_id",
                "dossier_path",
            )
        )
        or document.get("updated_at") is not None
    )
    receipts = validate_task_receipts()
    if not receipts["valid"]:
        errors.extend(
            f"Codex task receipts: {message}" for message in receipts["errors"]
        )
    receipt_validation = validate_codex_artifact_receipts(
        document,
        receipts,
        stage=receipt_stage,
        scope_id=receipt_scope,
        producer_required=status in {"in-review", "approved"},
        review_required=status == "approved",
        acceptance_required=status == "approved",
        validate_references=status != "stale",
        subject_sha256=governed_subject_sha256(document),
    )
    errors.extend(
        f"{label} receipts: {message}"
        for message in receipt_validation["errors"]
    )
    if has_work and not entry_authorized and not historical_acceptance:
        errors.append(f"{label} work is forbidden before its upstream milestone is accepted")
    if status == "not-started":
        if has_work:
            errors.append(f"{label} not-started record must not contain acceptance evidence")
    if status in {"in-review", "approved"}:
        if document.get("source_critical_sha256") != critical_sha256:
            errors.append(f"{label} source_critical_sha256 is stale")
        if (
            not historical_acceptance
            and document.get("translation_snapshot_sha256") != translation_snapshot
        ):
            errors.append(f"{label} translation_snapshot_sha256 is stale")
    if status == "approved":
        if not historical_acceptance and not machine_evidence_complete:
            errors.append(f"{label} cannot approve incomplete machine evidence")
        if not _is_timezone_aware_iso8601(document.get("updated_at")):
            errors.append(f"{label} approved status requires timezone-aware updated_at")
    return {
        "valid": not errors,
        "status": status,
        "has_work": has_work,
        "complete": bool(
            status == "approved"
            and receipt_validation["receipt_chain_accepted"]
            and not errors
        ),
        "receipt_chain_accepted": receipt_validation["receipt_chain_accepted"],
        "errors": errors,
    }


def validate_translation_issues(
    corpus: Corpus,
    *,
    issues_path: Path = TRANSLATION_ISSUES_PATH,
    translation_dir: Path = TRANSLATION_DIR,
    metadata_path: Path = METADATA_TRANSLATION_PATH,
) -> dict[str, Any]:
    """Validate the target-text issue ledger used by M6 and M7."""
    errors: list[str] = []
    known_units = {unit.source_unit_id for unit in corpus.units}
    known_target_segments: set[str] = set()
    for path in sorted(translation_dir.glob("*.json")):
        try:
            document = load_json(path)
        except PipelineError as exc:
            errors.append(f"cannot inspect target segment scopes in {path.name}: {exc}")
            continue
        segments = document.get("segments", [])
        if isinstance(segments, list):
            for segment in segments:
                if isinstance(segment, dict) and isinstance(
                    segment.get("target_segment_id"), str
                ):
                    known_target_segments.add(segment["target_segment_id"])
    known_metadata_segments: set[str] = set()
    if metadata_path.exists():
        try:
            metadata_document = load_json(metadata_path)
        except PipelineError as exc:
            errors.append(f"cannot inspect metadata issue scopes: {exc}")
        else:
            segments = metadata_document.get("segments", [])
            if isinstance(segments, list):
                for segment in segments:
                    if isinstance(segment, dict) and isinstance(
                        segment.get("target_segment_id"), str
                    ):
                        known_metadata_segments.add(segment["target_segment_id"])

    try:
        with issues_path.open(
            "r", encoding="utf-8", newline=""
        ) as handle:
            raw_rows = list(csv.reader(handle, delimiter="\t"))
    except FileNotFoundError:
        return {
            "valid": False,
            "issue_count": 0,
            "open_count": 0,
            "unresolved_high_severity_count": 0,
            "errors": ["translation issue ledger is missing"],
        }
    if not raw_rows or tuple(raw_rows[0]) != TRANSLATION_ISSUE_HEADER:
        return {
            "valid": False,
            "issue_count": 0,
            "open_count": 0,
            "unresolved_high_severity_count": 0,
            "errors": ["translation issue ledger header mismatch"],
        }

    seen_ids: set[str] = set()
    active_count = 0
    unresolved_high = 0
    rows: list[dict[str, str]] = []
    for row_number, values in enumerate(raw_rows[1:], start=2):
        prefix = f"translation-issues.tsv:{row_number}"
        if len(values) != len(TRANSLATION_ISSUE_HEADER):
            errors.append(
                f"{prefix}: expected {len(TRANSLATION_ISSUE_HEADER)} fields"
            )
            continue
        row = dict(zip(TRANSLATION_ISSUE_HEADER, values, strict=True))
        rows.append(row)
        issue_id = row["issue_id"]
        if not re.fullmatch(r"TGT-[0-9]{6}", issue_id):
            errors.append(f"{prefix}: invalid issue_id {issue_id!r}")
        elif issue_id in seen_ids:
            errors.append(f"{prefix}: duplicate issue_id {issue_id}")
        seen_ids.add(issue_id)
        scope_kind = row["scope_kind"]
        scope_id = row["scope_id"]
        if scope_kind == "source-unit":
            if scope_id not in known_units:
                errors.append(f"{prefix}: unknown source-unit scope {scope_id!r}")
        elif scope_kind == "target-segment":
            if scope_id not in known_target_segments:
                errors.append(f"{prefix}: unknown target-segment scope {scope_id!r}")
        elif scope_kind == "metadata-segment":
            if scope_id not in known_metadata_segments:
                errors.append(f"{prefix}: unknown metadata-segment scope {scope_id!r}")
        elif scope_kind == "book":
            if scope_id != "BOOK":
                errors.append(f"{prefix}: book scope_id must be BOOK")
        else:
            errors.append(f"{prefix}: invalid scope_kind {scope_kind!r}")
        if row["severity"] not in TRANSLATION_ISSUE_SEVERITIES:
            errors.append(f"{prefix}: invalid severity {row['severity']!r}")
        if row["category"] not in TRANSLATION_ISSUE_CATEGORIES:
            errors.append(f"{prefix}: invalid category {row['category']!r}")
        status = row["status"]
        if status not in TRANSLATION_ISSUE_STATUSES:
            errors.append(f"{prefix}: invalid status {status!r}")
        if not row["summary"].strip():
            errors.append(f"{prefix}: summary is required")
        if not is_canonical_codex_task_id(row["owner_task_id"].strip()):
            errors.append(
                f"{prefix}: owner_task_id must be a canonical Codex task path or runtime UUID"
            )
        if not _is_timezone_aware_iso8601(row["updated_at"]):
            errors.append(f"{prefix}: updated_at must be timezone-aware ISO-8601")
        if status in {"resolved", "waived"} and not row["resolution"].strip():
            errors.append(f"{prefix}: resolved or waived issue requires resolution")
        if status in {"open", "in-review"}:
            active_count += 1
            if row["severity"] in {"high", "critical"}:
                unresolved_high += 1
    return {
        "valid": not errors,
        "issue_count": len(rows),
        "open_count": active_count,
        "unresolved_high_severity_count": unresolved_high,
        "errors": errors,
    }


def build_expected_master_artifacts(
    corpus: Corpus,
    *,
    critical_sha256: str,
    translation_snapshot: str,
) -> dict[str, bytes]:
    """Render the canonical local master deterministically from approved targets."""
    metadata_source = build_metadata_source(corpus)
    metadata_document = load_json(METADATA_TRANSLATION_PATH)
    metadata_segments = metadata_document.get("segments")
    if not isinstance(metadata_segments, list):
        raise PipelineError("metadata translation has no segment array")
    source_item_by_id = {
        item["source_id"]: item for item in metadata_source["items"]
    }
    source_order = {
        item["source_id"]: index for index, item in enumerate(metadata_source["items"])
    }
    normalized_metadata: list[dict[str, Any]] = []
    for segment in metadata_segments:
        if not isinstance(segment, dict):
            raise PipelineError("metadata translation contains a non-object segment")
        source_ids = segment.get("source_ids")
        if not isinstance(source_ids, list) or not source_ids:
            raise PipelineError("metadata translation segment has no source_ids")
        if any(source_id not in source_item_by_id for source_id in source_ids):
            raise PipelineError("metadata translation refers to an unknown source item")
        english = segment.get("en")
        if not isinstance(english, str) or not english.strip():
            raise PipelineError("metadata translation contains empty English")
        normalized_metadata.append(
            {
                "target_segment_id": segment.get("target_segment_id"),
                "source_ids": list(source_ids),
                "en": english,
                "first_order": min(source_order[source_id] for source_id in source_ids),
            }
        )
    normalized_metadata.sort(key=lambda row: row["first_order"])
    metadata_by_source: dict[str, dict[str, Any]] = {}
    for segment in normalized_metadata:
        for source_id in segment["source_ids"]:
            if source_id in metadata_by_source:
                raise PipelineError("metadata source item is covered more than once")
            metadata_by_source[source_id] = segment

    paragraph_by_id = {
        paragraph.paragraph_id: paragraph for paragraph in corpus.paragraphs
    }
    bilingual_rows: list[dict[str, Any]] = []
    for segment in normalized_metadata:
        bilingual_rows.append(
            {
                "kind": "metadata",
                "target_segment_id": segment["target_segment_id"],
                "source_ids": segment["source_ids"],
                "zh_critical": [
                    source_item_by_id[source_id]["zh_critical"]
                    for source_id in segment["source_ids"]
                ],
                "en": segment["en"],
            }
        )

    english_blocks: list[str] = []
    emitted_metadata: set[str] = set()

    def emit_metadata(source_id: str) -> None:
        segment = metadata_by_source.get(source_id)
        if segment is None:
            raise PipelineError(f"metadata source item is untranslated: {source_id}")
        target_id = str(segment["target_segment_id"])
        if target_id not in emitted_metadata:
            english_blocks.append(str(segment["en"]).strip())
            emitted_metadata.add(target_id)

    for item in metadata_source["items"]:
        if item["kind"] == "paratext":
            emit_metadata(item["source_id"])

    units_by_volume: defaultdict[str, list[SourceUnit]] = defaultdict(list)
    for unit in corpus.units:
        units_by_volume[unit.volume_id].append(unit)
    target_segment_count = len(normalized_metadata)
    for volume in corpus.volumes:
        emit_metadata(f"{volume.volume_id}-H")
        for unit in units_by_volume[volume.volume_id]:
            unit_path = TRANSLATION_DIR / f"{unit.source_unit_id}.json"
            document = load_json(unit_path)
            segments = document.get("segments")
            if not isinstance(segments, list):
                raise PipelineError(f"{unit_path.name} has no segment array")
            number_label = (
                str(unit.declared_start)
                if unit.declared_start == unit.declared_end
                else f"{unit.declared_start}\u2013{unit.declared_end}"
            )
            chapter_label = (
                f"Chapter {number_label}"
                if unit.declared_start == unit.declared_end
                else f"Chapters {number_label}"
            )
            title_en = document.get("chapter_title_en")
            if isinstance(title_en, str) and title_en.strip():
                chapter_label += f": {title_en.strip()}"
            english_blocks.append(chapter_label)
            bilingual_rows.append(
                {
                    "kind": "chapter-heading",
                    "target_segment_id": f"{unit.source_unit_id}-H",
                    "source_ids": [unit.source_unit_id],
                    "zh_critical": [unit.heading_critical],
                    "en": chapter_label,
                }
            )
            for segment in segments:
                if not isinstance(segment, dict):
                    raise PipelineError(f"{unit_path.name} contains a non-object segment")
                source_ids = segment.get("source_paragraph_ids")
                english = segment.get("en")
                if not isinstance(source_ids, list) or not source_ids:
                    raise PipelineError(f"{unit_path.name} contains an unaligned segment")
                if any(source_id not in paragraph_by_id for source_id in source_ids):
                    raise PipelineError(f"{unit_path.name} refers to an unknown paragraph")
                if not isinstance(english, str) or not english.strip():
                    raise PipelineError(f"{unit_path.name} contains empty English")
                english_blocks.append(english.strip())
                bilingual_rows.append(
                    {
                        "kind": "paragraph",
                        "target_segment_id": segment.get("target_segment_id"),
                        "source_ids": list(source_ids),
                        "zh_critical": [
                            paragraph_by_id[source_id].zh_critical
                            for source_id in source_ids
                        ],
                        "en": english,
                    }
                )
                target_segment_count += 1

    english_bytes = ("\n\n".join(english_blocks) + "\n").encode("utf-8")
    bilingual_bytes = "".join(
        json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
        for row in bilingual_rows
    ).encode("utf-8")
    manifest = {
        "schema_version": 1,
        "source_critical_sha256": critical_sha256,
        "translation_snapshot_sha256": translation_snapshot,
        "source_units": len(corpus.units),
        "source_paragraphs": len(corpus.paragraphs),
        "metadata_source_items": len(metadata_source["items"]),
        "target_segments": target_segment_count,
        "bilingual_records": len(bilingual_rows),
        "files": [
            {
                "path": "build/master/immortal-defiance.en.txt",
                "sha256": sha256_bytes(english_bytes),
            },
            {
                "path": "build/master/immortal-defiance.bilingual.jsonl",
                "sha256": sha256_bytes(bilingual_bytes),
            },
        ],
    }
    manifest_bytes = (
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=False) + "\n"
    ).encode("utf-8")
    return {
        "build/master/immortal-defiance.en.txt": english_bytes,
        "build/master/immortal-defiance.bilingual.jsonl": bilingual_bytes,
        "build/master/manifest.json": manifest_bytes,
    }


def validate_local_master_artifacts(
    *,
    corpus: Corpus,
    entry_authorized: bool,
    critical_sha256: str,
    translation_snapshot: str,
    translation_issues: dict[str, Any],
) -> dict[str, Any]:
    errors: list[str] = []
    checksum_document = load_json(LOCAL_MASTER_CHECKSUMS_PATH)
    checksum_keys = {
        "schema_version",
        "status",
        "source_critical_sha256",
        "translation_snapshot_sha256",
        "files",
        "tree_sha256",
        "generated_at",
        "notes",
    }
    if set(checksum_document) != checksum_keys:
        errors.append("local-master-checksums.json keys mismatch")
    if checksum_document.get("schema_version") != 1:
        errors.append("local-master-checksums.json schema_version must be 1")
    checksum_status = checksum_document.get("status")
    if checksum_status not in {"not-started", "frozen", "stale"}:
        errors.append(f"local-master-checksums.json invalid status {checksum_status!r}")
    if not isinstance(checksum_document.get("notes"), str):
        errors.append("local-master-checksums.json notes must be a string")
    files = checksum_document.get("files")
    if not isinstance(files, list):
        errors.append("local-master-checksums.json files must be an array")
        files = []
    checksum_has_work = bool(
        checksum_status != "not-started"
        or files
        or checksum_document.get("source_critical_sha256") is not None
        or checksum_document.get("translation_snapshot_sha256") is not None
        or checksum_document.get("tree_sha256") is not None
        or checksum_document.get("generated_at") is not None
    )
    if checksum_has_work and not entry_authorized:
        errors.append("local master checksum work is forbidden before M6 acceptance")
    if checksum_status == "not-started" and checksum_has_work:
        errors.append("not-started local master checksum record must be empty")
    seen_paths: set[str] = set()
    normalized_files: list[dict[str, str]] = []
    for index, row in enumerate(files, start=1):
        prefix = f"local-master-checksums.json file {index}"
        if not isinstance(row, dict) or set(row) != {"path", "sha256"}:
            errors.append(f"{prefix}: must contain exactly path and sha256")
            continue
        path_value = row.get("path")
        digest = row.get("sha256")
        if (
            not isinstance(path_value, str)
            or not path_value
            or Path(path_value).is_absolute()
        ):
            errors.append(f"{prefix}: path must be a relative workspace path")
            continue
        path = (ROOT / path_value).resolve()
        try:
            path.relative_to(ROOT.resolve())
        except ValueError:
            errors.append(f"{prefix}: path escapes the workspace")
            continue
        if not Path(path_value).as_posix().startswith("build/master/"):
            errors.append(f"{prefix}: every local-master artifact must be under build/master/")
            continue
        if path_value in seen_paths:
            errors.append(f"{prefix}: duplicate path {path_value}")
        seen_paths.add(path_value)
        if not isinstance(digest, str) or not re.fullmatch(r"[A-F0-9]{64}", digest):
            errors.append(f"{prefix}: invalid SHA-256")
            continue
        actual = sha256_bytes(path.read_bytes()) if path.exists() else None
        if checksum_status == "frozen" and actual != digest:
            errors.append(f"{prefix}: file is missing or checksum has drifted")
        normalized_files.append({"path": path_value, "sha256": digest})
    expected_tree_hash = sha256_text(
        json.dumps(
            sorted(normalized_files, key=lambda row: row["path"]),
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    if checksum_status == "frozen":
        master_root = ROOT / "build" / "master"
        actual_master_paths = {
            path.relative_to(ROOT).as_posix()
            for path in master_root.rglob("*")
            if path.is_file()
        } if master_root.exists() else set()
        declared_master_paths = {row["path"] for row in normalized_files}
        if not LOCAL_MASTER_REQUIRED_PATHS.issubset(declared_master_paths):
            errors.append(
                "frozen local master is missing one or more required canonical artifacts"
            )
        if declared_master_paths != actual_master_paths:
            errors.append(
                "local-master checksum paths must equal the complete recursive build/master file set"
            )
        if checksum_document.get("source_critical_sha256") != critical_sha256:
            errors.append("local-master-checksums.json source hash is stale")
        if checksum_document.get("translation_snapshot_sha256") != translation_snapshot:
            errors.append("local-master-checksums.json translation snapshot is stale")
        if not normalized_files:
            errors.append("frozen local master requires at least one checksummed file")
        if checksum_document.get("tree_sha256") != expected_tree_hash:
            errors.append("local-master-checksums.json tree_sha256 is stale")
        if not _is_timezone_aware_iso8601(checksum_document.get("generated_at")):
            errors.append("frozen local master requires timezone-aware generated_at")
        try:
            expected_artifacts = build_expected_master_artifacts(
                corpus,
                critical_sha256=critical_sha256,
                translation_snapshot=translation_snapshot,
            )
        except PipelineError as exc:
            errors.append(f"canonical local master cannot be rendered: {exc}")
        else:
            for relative, expected_bytes in expected_artifacts.items():
                candidate = ROOT / relative
                if not candidate.exists() or candidate.read_bytes() != expected_bytes:
                    errors.append(
                        f"canonical local-master content differs from the current approved target: {relative}"
                    )

    qa_document = load_json(FINAL_QA_PATH)
    qa_keys = {
        "schema_version",
        "status",
        "source_critical_sha256",
        "translation_snapshot_sha256",
        "checks",
        "producer_receipt_id",
        "review_receipt_id",
        "adjudication_receipt_id",
        "dossier_path",
        "updated_at",
        "notes",
    }
    if set(qa_document) != qa_keys:
        errors.append("final-qa.json keys mismatch")
    if qa_document.get("schema_version") != 1:
        errors.append("final-qa.json schema_version must be 1")
    qa_status = qa_document.get("status")
    if qa_status not in {"not-started", "in-review", "approved", "stale"}:
        errors.append(f"final-qa.json invalid status {qa_status!r}")
    if not isinstance(qa_document.get("notes"), str):
        errors.append("final-qa.json notes must be a string")
    checks = qa_document.get("checks")
    if not isinstance(checks, list):
        errors.append("final-qa.json checks must be an array")
        checks = []
    qa_has_work = bool(
        qa_status != "not-started"
        or checks
        or qa_document.get("source_critical_sha256") is not None
        or qa_document.get("translation_snapshot_sha256") is not None
        or any(
            qa_document.get(field_name) is not None
            for field_name in (
                "producer_receipt_id",
                "review_receipt_id",
                "adjudication_receipt_id",
                "dossier_path",
            )
        )
        or qa_document.get("updated_at") is not None
    )
    qa_receipts = validate_task_receipts()
    if not qa_receipts["valid"]:
        errors.extend(
            f"Codex task receipts: {message}" for message in qa_receipts["errors"]
        )
    qa_receipt_validation = validate_codex_artifact_receipts(
        qa_document,
        qa_receipts,
        stage="M7",
        scope_id="MASTER",
        producer_required=qa_status in {"in-review", "approved"},
        review_required=qa_status == "approved",
        acceptance_required=qa_status == "approved",
        validate_references=qa_status != "stale",
        subject_sha256=governed_subject_sha256(qa_document),
    )
    errors.extend(
        f"final-qa.json receipts: {message}"
        for message in qa_receipt_validation["errors"]
    )
    if qa_has_work and not entry_authorized:
        errors.append("final QA is forbidden before M6 acceptance")
    if qa_status == "not-started" and qa_has_work:
        errors.append("not-started final QA record must be empty")
    required_checks = {
        "source-critical-identity",
        "translation-snapshot-identity",
        "unit-and-metadata-coverage",
        "bilingual-approval",
        "no-high-severity-target-blockers",
        "rebuild-verification",
    }
    seen_checks: set[str] = set()
    passed_checks: set[str] = set()
    all_checks_pass = True
    for index, row in enumerate(checks, start=1):
        prefix = f"final-qa.json check {index}"
        if not isinstance(row, dict) or set(row) != {"check_id", "passed", "evidence"}:
            errors.append(f"{prefix}: keys mismatch")
            all_checks_pass = False
            continue
        check_id = row.get("check_id")
        if not isinstance(check_id, str) or check_id not in required_checks:
            errors.append(f"{prefix}: unknown check_id {check_id!r}")
        elif check_id in seen_checks:
            errors.append(f"{prefix}: duplicate check_id {check_id}")
        else:
            seen_checks.add(check_id)
        if not isinstance(row.get("passed"), bool):
            errors.append(f"{prefix}: passed must be boolean")
            all_checks_pass = False
        elif not row["passed"]:
            all_checks_pass = False
        elif check_id in required_checks:
            passed_checks.add(check_id)
        if (
            check_id == "no-high-severity-target-blockers"
            and row.get("passed") is True
            and (
                not translation_issues.get("valid")
                or translation_issues.get("unresolved_high_severity_count") != 0
            )
        ):
            errors.append(
                f"{prefix}: target blocker check conflicts with the translation issue ledger"
            )
            all_checks_pass = False
        if not isinstance(row.get("evidence"), str) or not row["evidence"].strip():
            errors.append(f"{prefix}: evidence is required")
    if qa_status == "approved":
        if qa_document.get("source_critical_sha256") != critical_sha256:
            errors.append("final-qa.json source hash is stale")
        if qa_document.get("translation_snapshot_sha256") != translation_snapshot:
            errors.append("final-qa.json translation snapshot is stale")
        if seen_checks != required_checks or not all_checks_pass:
            errors.append("approved final QA requires every locked check to pass")
        if not _is_timezone_aware_iso8601(qa_document.get("updated_at")):
            errors.append("approved final QA requires timezone-aware updated_at")
    complete = bool(
        checksum_status == "frozen"
        and qa_status == "approved"
        and qa_receipt_validation["receipt_chain_accepted"]
        and not errors
    )
    return {
        "valid": not errors,
        "complete": complete,
        "has_work": checksum_has_work or qa_has_work,
        "checksum_status": checksum_status,
        "qa_status": qa_status,
        "receipt_chain_accepted": qa_receipt_validation[
            "receipt_chain_accepted"
        ],
        "checks_passed": len(passed_checks),
        "checks_total": len(required_checks),
        "errors": errors,
    }


def build_translation_volume_rollup(
    corpus: Corpus,
    translation_report: dict[str, Any],
    volume_plan: dict[str, Any],
) -> dict[str, Any]:
    summaries = {
        row["source_unit_id"]: row for row in translation_report.get("files", [])
    }
    packages_by_scope = (
        translation_report.get("work_packages", {}).get("by_scope", {})
    )
    rows: list[dict[str, Any]] = []
    for planned in volume_plan.get("rows", []):
        unit_ids = planned.get("source_unit_ids", [])
        unit_rows = [summaries.get(unit_id) for unit_id in unit_ids]
        present = sum(row is not None for row in unit_rows)
        draft_complete = sum(
            bool(
                row
                and row.get("status") in {"draft", "review", "approved"}
                and row.get("complete_source_coverage")
                and row.get("empty_english_segments") == 0
                and row.get("title_translated")
            )
            for row in unit_rows
        )
        review_complete = sum(
            bool(
                row
                and row.get("status") in {"review", "approved"}
                and row.get("complete_source_coverage")
                and row.get("empty_english_segments") == 0
                and row.get("title_translated")
            )
            for row in unit_rows
        )
        approved = sum(
            bool(
                row
                and row.get("status") == "approved"
                and row.get("complete_source_coverage")
                and row.get("empty_english_segments") == 0
                and row.get("title_translated")
            )
            for row in unit_rows
        )
        expected_units = int(planned.get("expected_units", 0))
        covered_paragraphs = sum(
            int(row.get("source_paragraphs_covered", 0))
            for row in unit_rows
            if row is not None
        )
        expected_paragraphs = int(planned.get("expected_paragraphs", 0))
        package = packages_by_scope.get(planned.get("checkpoint_id"), {})
        rows.append(
            {
                "checkpoint_id": planned.get("checkpoint_id"),
                "volume_id": planned.get("volume_id"),
                "first_source_unit": planned.get("first_source_unit"),
                "last_source_unit": planned.get("last_source_unit"),
                "expected_units": expected_units,
                "expected_paragraphs": expected_paragraphs,
                "covered_paragraphs": covered_paragraphs,
                "zh_characters_reference": int(
                    planned.get("zh_characters_reference", 0)
                ),
                "delivery_order": int(planned.get("delivery_order", 0)),
                "present_units": present,
                "draft_complete_units": draft_complete,
                "review_complete_units": review_complete,
                "approved_units": approved,
                "m5_package_produced": bool(package.get("m5_produced")),
                "m6_package_reviewed": bool(package.get("m6_reviewed")),
                "m6_package_approved": bool(package.get("m6_approved")),
                "draft_checkpoint_complete": bool(
                    draft_complete == expected_units and package.get("m5_produced")
                ),
                "review_checkpoint_complete": bool(
                    review_complete == expected_units and package.get("m6_reviewed")
                ),
                "approved_checkpoint_complete": bool(
                    approved == expected_units and package.get("m6_approved")
                ),
                "paragraph_coverage_complete": covered_paragraphs
                == expected_paragraphs,
            }
        )
    totals = {
        "expected_units": sum(row["expected_units"] for row in rows),
        "present_units": sum(row["present_units"] for row in rows),
        "draft_complete_units": sum(row["draft_complete_units"] for row in rows),
        "review_complete_units": sum(row["review_complete_units"] for row in rows),
        "approved_units": sum(row["approved_units"] for row in rows),
        "expected_paragraphs": sum(row["expected_paragraphs"] for row in rows),
        "covered_paragraphs": sum(row["covered_paragraphs"] for row in rows),
        "zh_characters_reference": sum(
            row["zh_characters_reference"] for row in rows
        ),
    }
    return {"rows": rows, "totals": totals}


def _milestone_row(
    definition: dict[str, Any],
    *,
    machine_checks: dict[str, bool],
    progress: dict[str, Any],
    dependency_rows: dict[str, dict[str, Any]],
    decisions: dict[str, bool],
    artifact_locks: dict[str, Any],
    has_work: bool,
) -> dict[str, Any]:
    dependencies = definition["depends_on"]
    dependency_states = {
        dependency: dependency_rows[dependency]["state"] for dependency in dependencies
    }
    dependencies_accepted = all(
        state == "accepted" for state in dependency_states.values()
    )
    decision_names = definition["decision_names"]
    decision_values = {name: bool(decisions.get(name, False)) for name in decision_names}
    lock_verified = artifact_locks.get("verified", {})
    lock_states = artifact_locks.get("states", {})
    all_decisions = all(decision_values.values())
    all_locks = all(lock_verified.get(name, False) for name in decision_names)
    machine_pass = all(machine_checks.values())
    if any(
        decision_values[name] and not lock_verified.get(name, False)
        for name in decision_names
    ):
        lock_state = "drifted"
    elif all_decisions and all_locks:
        lock_state = "verified"
    else:
        lock_state = "inactive"
    true_decision_lock_drift = any(
        decision_values[name] and not lock_verified.get(name, False)
        for name in decision_names
    )
    if not dependencies_accepted:
        state = "stale" if any(decision_values.values()) else "blocked"
    elif true_decision_lock_drift:
        state = "stale"
    elif machine_pass and all_decisions and all_locks:
        state = "accepted"
    elif all_decisions and not machine_pass:
        state = "stale"
    elif machine_pass:
        state = "awaiting_acceptance"
    elif any(decision_values.values()):
        state = "in_progress"
    elif not has_work and int(progress.get("current", 0)) == 0:
        state = "not_started"
    else:
        state = "in_progress"
    blockers: list[str] = []
    blockers.extend(
        f"dependency_not_accepted:{milestone_id}"
        for milestone_id, dependency_state in dependency_states.items()
        if dependency_state != "accepted"
    )
    blockers.extend(
        f"machine:{name}" for name, passed in machine_checks.items() if not passed
    )
    blockers.extend(
        f"decision:{name}" for name, passed in decision_values.items() if not passed
    )
    blockers.extend(
        f"artifact_lock:{name}"
        for name, passed in decision_values.items()
        if passed and not lock_verified.get(name, False)
    )
    row = {
        "milestone_id": definition["milestone_id"],
        "title_zh": definition["title_zh"],
        "state": state,
        "dependencies": dependency_states,
        "machine_profile": definition["machine_profile"],
        "machine_checks": machine_checks,
        "machine_pass": machine_pass,
        "decisions": decision_values,
        "lock_state": lock_state,
        "lock_groups": {
            name: lock_states.get(name, "inactive") for name in decision_names
        },
        "progress": progress,
        "blockers": blockers,
    }
    row["evidence_digest"] = sha256_text(
        json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    )
    return row


def compute_pretranslation_milestones(
    audit: dict[str, Any],
    contract: dict[str, Any],
    volume_plan: dict[str, Any],
    *,
    pilot_report: dict[str, Any] | None = None,
    style_report: dict[str, Any] | None = None,
    purpose: str = "construction",
) -> dict[str, Any]:
    # Migration revalidates inherited literary responsibility, not rebuildable
    # search-cache readiness. Construction keeps its original checks and output.
    if purpose not in {"construction", "legacy-literary-migration"}:
        raise PipelineError(f"Unsupported pretranslation verification purpose: {purpose!r}")
    gate_document = load_json(GATE_PATH)
    decisions = validate_editorial_decisions(gate_document)
    locks = validate_gate_artifact_locks(gate_document, decisions)
    definitions = {
        milestone["milestone_id"]: milestone for milestone in contract["milestones"]
    }
    rows: dict[str, dict[str, Any]] = {}
    expected = load_config()["expected_structure"]
    foundation_checks = {
        "milestone_contract_valid": True,
        "translation_volume_plan_valid": bool(volume_plan.get("valid")),
        "baseline_verified": audit["source"]["sha256"]
        == load_config()["expected_source"]["sha256"],
        "volume_count_verified": audit["structure"]["volumes"] == expected["volumes"],
        "source_unit_count_verified": audit["structure"]["source_units"]
        == expected["source_units"],
        "structure_coverage_verified": not audit["structure"]["coverage"][
            "missing_declared_numbers_after_range_expansion"
        ],
        "expected_repeated_numbers_only": audit["structure"]["coverage"][
            "repeated_declared_numbers_after_range_expansion"
        ]
        == expected["repeated_declared_numbers"],
        "critical_text_clean": bool(
            audit["critical"]["quote_balance"] == 0
            and not any(audit["critical"]["unicode_anomalies"].values())
            and audit["critical"]["body_lines_with_four_ascii_spaces"] == 0
        ),
        **({"search_index_verified": audit.get("search_index", {}).get("valid", False)}
           if purpose == "construction" else {}),
        "termbase_valid": audit.get("termbase", {}).get(
            "foundation_valid", audit.get("termbase", {}).get("valid", False)
        ),
        "codex_task_receipts_valid": audit.get("task_receipts", {}).get(
            "valid", False
        ),
        "m0_codex_governance_chain_accepted": audit.get(
            "task_receipts", {}
        ).get("m0_project_chain", {}).get("valid", False),
    }
    rows["M0"] = _milestone_row(
        definitions["M0"],
        machine_checks=foundation_checks,
        progress={
            "current": sum(foundation_checks.values()),
            "total": len(foundation_checks),
            "unit": "foundation checks",
        },
        dependency_rows=rows,
        decisions=decisions,
        artifact_locks=locks,
        has_work=True,
    )
    alignment = audit.get("chinese_alignment", {})
    rows["M1"] = _milestone_row(
        definitions["M1"],
        machine_checks={
            "ledger_valid": bool(alignment.get("valid")),
            "all_scopes_final": bool(alignment.get("complete_for_translation")),
        },
        progress={
            "current": int(alignment.get("final_scope_count", 0)),
            "total": int(alignment.get("scope_total", 0)),
            "unit": "Chinese review scopes",
        },
        dependency_rows=rows,
        decisions=decisions,
        artifact_locks=locks,
        has_work=bool(alignment.get("reviewed_scope_count", 0)),
    )
    nomenclature = audit.get("nomenclature", {})
    m2_nomenclature = audit.get("m2_nomenclature", nomenclature)
    external_route = m2_nomenclature.get("acceptance_profile") == M2_EXTERNAL_PROFILE
    profile_matches = (definitions["M2"]["machine_profile"] == "zh-nomenclature-external-screening-final-v2") == external_route
    coverage = m2_nomenclature.get("external_screening" if external_route else "inventory_coverage", {})
    rows["M2"] = _milestone_row(
        definitions["M2"],
        machine_checks={
            "nomenclature_ledger_valid": bool(m2_nomenclature.get("valid")),
            **({"route_profile_matches": profile_matches} if external_route or definitions["M2"]["machine_profile"] == "zh-nomenclature-external-screening-final-v2" else {}),
            ("all_input_dispositions_complete" if external_route else "whole_corpus_inventory_complete"): bool(coverage.get("complete")),
            "chinese_research_complete": bool(
                m2_nomenclature.get("chinese_research_complete")
            ),
            "chinese_stage_snapshot_valid": bool(
                audit.get("m2_nomenclature_snapshot", {}).get("valid")
            ),
            "chinese_stage_snapshot_captured": bool(
                audit.get("m2_nomenclature_snapshot", {}).get("complete")
            ),
        },
        progress={
            "current": int(coverage.get("disposed_inputs" if external_route else "final_scope_count", 0)),
            "total": int(coverage.get("input_total" if external_route else "scope_total", 0)),
            "unit": "M2 locked input dispositions" if external_route else "N0 inventory scopes",
            **({"external_required": coverage.get("external_required_inputs", 0),
                "external_satisfied": coverage.get("external_satisfied_inputs", 0),
                "project_screening_accepted": bool(audit.get("m2_nomenclature_snapshot", {}).get("complete"))} if external_route else {}),
        },
        dependency_rows=rows,
        decisions=decisions,
        artifact_locks=locks,
        has_work=bool(
            coverage.get("disposed_inputs" if external_route else "reviewed_scope_count", 0)
            or audit.get("m2_nomenclature_snapshot", {}).get("has_work")
        ),
    )
    rows["M3"] = _milestone_row(
        definitions["M3"],
        machine_checks={
            "termbase_valid": audit.get("termbase", {}).get("valid", False),
            "nomenclature_ledger_valid": bool(nomenclature.get("valid")),
            "english_naming_complete": bool(nomenclature.get("english_naming_complete")),
            "english_naming_snapshot_valid": bool(
                audit.get("m3_naming_snapshot", {}).get("valid")
            ),
            "english_naming_snapshot_captured": bool(
                audit.get("m3_naming_snapshot", {}).get("complete")
            ),
        },
        progress={
            "current": int(nomenclature.get("approved_renderings", 0)),
            "total": int(nomenclature.get("active_item_count", 0)),
            "unit": "approved English renderings",
        },
        dependency_rows=rows,
        decisions=decisions,
        artifact_locks=locks,
        has_work=bool(
            nomenclature.get("english_work_started")
            or audit.get("m3_naming_snapshot", {}).get("has_work")
        ),
    )
    if pilot_report is not None and style_report is not None:
        rows["M4"] = _milestone_row(
            definitions["M4"],
            machine_checks={
                "pilot_record_valid": bool(pilot_report.get("valid")),
                "pilot_matrix_complete": bool(pilot_report.get("complete")),
                "style_freeze_valid": bool(style_report.get("valid")),
                "style_freeze_complete": bool(style_report.get("complete")),
            },
            progress={
                "current": len(pilot_report.get("approved_categories", [])),
                "total": len(pilot_report.get("required_categories", [])),
                "unit": "approved pilot categories",
            },
            dependency_rows=rows,
            decisions=decisions,
            artifact_locks=locks,
            has_work=bool(pilot_report.get("has_work") or style_report.get("has_work")),
        )
    return {
        "rows": rows, "decisions": decisions, "artifact_locks": locks,
        **({"purpose": purpose} if purpose != "construction" else {}),
    }


def evaluate_milestones(
    audit: dict[str, Any],
    corpus: Corpus,
    contract: dict[str, Any],
    volume_plan: dict[str, Any],
    pretranslation: dict[str, Any],
    *,
    input_fingerprint: str,
) -> dict[str, Any]:
    rows = dict(pretranslation["rows"])
    if "M4" not in rows:
        raise PipelineError("M4 cannot be evaluated without pilot and style reports")
    definitions = {
        milestone["milestone_id"]: milestone for milestone in contract["milestones"]
    }
    delivery = validate_delivery_gate()
    decisions = {**pretranslation["decisions"], **delivery["decisions"]}
    locks = {
        "verified": {
            **pretranslation["artifact_locks"]["verified"],
            **delivery["artifact_locks"]["verified"],
        },
        "states": {
            **pretranslation["artifact_locks"]["states"],
            **delivery["artifact_locks"]["states"],
        },
    }
    translation_report = audit["translation_qa"]
    translation_issues = audit.get("translation_issues", {})
    metadata = translation_report.get("metadata", {})
    volume_rollup = build_translation_volume_rollup(
        corpus, translation_report, volume_plan
    )
    totals = volume_rollup["totals"]
    snapshot = translation_snapshot_sha256()
    draft_machine_facts = _stage_machine_facts(
        quality_profile="full-draft-v1",
        corpus=corpus,
        translation_report=translation_report,
        metadata_report=metadata,
        translation_issues=translation_issues,
    )
    m5_historical = bool(
        delivery["decisions"]["full_draft_accepted"]
        and delivery["artifact_locks"]["verified"]["full_draft_accepted"]
    )
    m5_snapshot = validate_target_stage_snapshot(
        M5_TARGET_SNAPSHOT_PATH,
        milestone_id="M5",
        quality_profile="full-draft-v1",
        corpus=corpus,
        critical_sha256=audit["critical"]["sha256"],
        upstream_acceptance_digest=rows["M4"]["evidence_digest"],
        current_machine_facts=draft_machine_facts,
        historical_acceptance=m5_historical,
        volume_plan=volume_plan,
    )
    draft_effective_facts = (
        m5_snapshot.get("machine_facts", {})
        if m5_historical
        else draft_machine_facts
    )
    draft_evidence_complete = bool(
        all(draft_effective_facts.values()) and m5_snapshot["complete"]
    )
    full_draft_approval = validate_delivery_approval(
        FULL_DRAFT_APPROVAL_PATH,
        entry_authorized=rows["M4"]["state"] == "accepted",
        machine_evidence_complete=draft_evidence_complete,
        critical_sha256=audit["critical"]["sha256"],
        translation_snapshot=m5_snapshot.get("translation_snapshot_sha256"),
        historical_acceptance=m5_historical,
    )
    rows["M5"] = _milestone_row(
        definitions["M5"],
        machine_checks={
            **draft_effective_facts,
            "full_draft_snapshot_valid": bool(m5_snapshot.get("complete")),
            "full_draft_approval_valid": bool(full_draft_approval.get("complete")),
        },
        progress={
            "current": totals["draft_complete_units"],
            "total": len(corpus.units),
            "unit": "complete source-unit drafts",
        },
        dependency_rows=rows,
        decisions=decisions,
        artifact_locks=locks,
        has_work=bool(
            translation_report.get("translation_files")
            or metadata.get("present")
            or m5_snapshot.get("has_work")
            or full_draft_approval.get("has_work")
        ),
    )
    bilingual_machine_facts = _stage_machine_facts(
        quality_profile="bilingual-approved-v1",
        corpus=corpus,
        translation_report=translation_report,
        metadata_report=metadata,
        translation_issues=translation_issues,
    )
    m6_historical = bool(
        delivery["decisions"]["bilingual_edit_approved"]
        and delivery["artifact_locks"]["verified"]["bilingual_edit_approved"]
    )
    m6_snapshot = validate_target_stage_snapshot(
        M6_TARGET_SNAPSHOT_PATH,
        milestone_id="M6",
        quality_profile="bilingual-approved-v1",
        corpus=corpus,
        critical_sha256=audit["critical"]["sha256"],
        upstream_acceptance_digest=rows["M5"]["evidence_digest"],
        current_machine_facts=bilingual_machine_facts,
        historical_acceptance=m6_historical,
        volume_plan=volume_plan,
    )
    bilingual_effective_facts = (
        m6_snapshot.get("machine_facts", {})
        if m6_historical
        else bilingual_machine_facts
    )
    bilingual_evidence_complete = bool(
        all(bilingual_effective_facts.values()) and m6_snapshot["complete"]
    )
    bilingual_approval = validate_delivery_approval(
        BILINGUAL_EDIT_APPROVAL_PATH,
        entry_authorized=rows["M5"]["state"] == "accepted",
        machine_evidence_complete=bilingual_evidence_complete,
        critical_sha256=audit["critical"]["sha256"],
        translation_snapshot=m6_snapshot.get("translation_snapshot_sha256"),
        historical_acceptance=m6_historical,
    )
    rows["M6"] = _milestone_row(
        definitions["M6"],
        machine_checks={
            **bilingual_effective_facts,
            "bilingual_target_snapshot_valid": bool(m6_snapshot.get("complete")),
            "bilingual_edit_approval_valid": bool(bilingual_approval.get("complete")),
        },
        progress={
            "current": totals["approved_units"],
            "total": len(corpus.units),
            "unit": "approved source units",
        },
        dependency_rows=rows,
        decisions=decisions,
        artifact_locks=locks,
        has_work=bool(
            totals["review_complete_units"]
            or m6_snapshot.get("has_work")
            or bilingual_approval.get("has_work")
        ),
    )
    master_artifacts = validate_local_master_artifacts(
        corpus=corpus,
        entry_authorized=rows["M6"]["state"] == "accepted",
        critical_sha256=audit["critical"]["sha256"],
        translation_snapshot=snapshot,
        translation_issues=translation_issues,
    )
    m7_current_target_checks = {
        "current_translation_qa_valid": bool(translation_report.get("valid")),
        "current_source_units_approved": totals["approved_units"]
        == len(corpus.units),
        "current_metadata_approved": bool(
            metadata.get("present")
            and metadata.get("status") == "approved"
            and metadata.get("complete_source_coverage")
            and metadata.get("empty_english_segments") == 0
            and translation_report.get("work_packages", {}).get("m6_complete")
        ),
        "translation_issue_ledger_valid": bool(translation_issues.get("valid")),
        "no_unresolved_high_severity_target_text_blockers": (
            translation_issues.get("unresolved_high_severity_count") == 0
        ),
    }
    master_approval = validate_delivery_approval(
        BOOK_MASTER_APPROVAL_PATH,
        entry_authorized=rows["M6"]["state"] == "accepted",
        machine_evidence_complete=bool(
            rows["M6"]["state"] == "accepted"
            and all(m7_current_target_checks.values())
            and master_artifacts["complete"]
        ),
        critical_sha256=audit["critical"]["sha256"],
        translation_snapshot=snapshot,
    )
    rows["M7"] = _milestone_row(
        definitions["M7"],
        machine_checks={
            "bilingual_edit_accepted": rows["M6"]["state"] == "accepted",
            **m7_current_target_checks,
            "local_master_artifacts_valid": bool(master_artifacts.get("complete")),
            "local_master_approval_valid": bool(master_approval.get("complete")),
        },
        progress={
            "current": int(master_artifacts.get("checks_passed", 0)),
            "total": int(master_artifacts.get("checks_total", 5)),
            "unit": "final master QA checks",
        },
        dependency_rows=rows,
        decisions=decisions,
        artifact_locks=locks,
        has_work=bool(master_approval.get("has_work")),
    )
    ordered_rows = [rows[milestone_id] for milestone_id in MILESTONE_IDS]
    report = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "plan_id": contract["plan_id"],
        "contract_sha256": sha256_bytes(MILESTONE_CONTRACT_PATH.read_bytes()),
        "input_fingerprint": input_fingerprint,
        "source_sha256": audit["source"]["sha256"],
        "critical_sha256": audit["critical"]["sha256"],
        "translation_snapshot_sha256": snapshot,
        "formal_translation_entry_authorized": rows["M4"]["state"] == "accepted",
        "project_complete": rows["M7"]["state"] == "accepted",
        "milestones": ordered_rows,
        "volume_checkpoints": volume_rollup,
        "delivery_approvals": {
            "full_draft": full_draft_approval,
            "full_draft_snapshot": m5_snapshot,
            "bilingual_edit": bilingual_approval,
            "bilingual_edit_snapshot": m6_snapshot,
            "local_master": master_approval,
            "local_master_artifacts": master_artifacts,
        },
    }
    report["evidence_digest"] = sha256_text(
        json.dumps(
            {key: value for key, value in report.items() if key != "generated_at"},
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    return report


def milestones_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# 项目里程碑状态",
        "",
        f"正式全文翻译放行：{'是' if report['formal_translation_entry_authorized'] else '否'}。",
        f"本地主母版完成：{'是' if report['project_complete'] else '否'}。",
        "",
        "| 里程碑 | 状态 | 进度 | 证据锁 |",
        "|---|---|---:|---|",
    ]
    for row in report["milestones"]:
        progress = row["progress"]
        lines.append(
            f"| {row['milestone_id']} {row['title_zh']} | `{row['state']}` | "
            f"{progress['current']:,}/{progress['total']:,} {progress['unit']} | "
            f"`{row['lock_state']}` |"
        )
    lines.extend(
        [
            "",
            "`not_started` 表示上游已满足但尚无工作记录；`blocked` 表示上游尚未接受；"
            "`awaiting_acceptance` 表示机器退出条件已满足而 Codex 反审、裁定或锁定尚未齐全；"
            "`stale` 表示曾作出决定但证据、依赖或机器条件已经失效。",
            "",
        ]
    )
    return "\n".join(lines)


def evaluate_gate(
    audit: dict[str, Any],
    pretranslation: dict[str, Any] | None = None,
) -> dict[str, Any]:
    gate_document = load_json(GATE_PATH)
    decisions = validate_editorial_decisions(gate_document)
    artifact_locks = validate_gate_artifact_locks(gate_document, decisions)
    expected = load_config()["expected_structure"]
    machine_checks = {
        "baseline_verified": audit["source"]["sha256"]
        == load_config()["expected_source"]["sha256"],
        "volume_count_verified": audit["structure"]["volumes"]
        == expected["volumes"],
        "source_unit_count_verified": audit["structure"]["source_units"]
        == expected["source_units"],
        "chapter_coverage_verified": not audit["structure"]["coverage"][
            "missing_declared_numbers_after_range_expansion"
        ],
        "expected_repeated_numbers_only": audit["structure"]["coverage"][
            "repeated_declared_numbers_after_range_expansion"
        ]
        == expected["repeated_declared_numbers"],
        "quote_balance_verified": audit["critical"]["quote_balance"] == 0,
        "unicode_clean": not any(audit["critical"]["unicode_anomalies"].values()),
        "indentation_normalized": audit["critical"][
            "body_lines_with_four_ascii_spaces"
        ]
        == 0,
        "search_index_verified": audit.get("search_index", {}).get("valid", False),
        "termbase_valid": audit.get("termbase", {}).get("valid", False),
        "codex_task_receipts_valid": audit.get("task_receipts", {}).get(
            "valid", False
        ),
        "m0_codex_governance_chain_accepted": audit.get(
            "task_receipts", {}
        ).get("m0_project_chain", {}).get("valid", False),
        "chinese_alignment_ledger_valid": audit.get("chinese_alignment", {}).get(
            "valid", False
        ),
        "full_text_alignment_coverage_complete": audit.get(
            "chinese_alignment", {}
        ).get("complete_for_translation", False),
        "nomenclature_ledger_valid": audit.get("nomenclature", {}).get(
            "valid", False
        ),
        "chinese_nomenclature_research_complete": audit.get(
            "m2_nomenclature", audit.get("nomenclature", {})
        ).get("chinese_research_complete", False),
        "chinese_nomenclature_snapshot_valid": audit.get(
            "m2_nomenclature_snapshot", {}
        ).get("valid", False),
        "chinese_nomenclature_snapshot_captured": audit.get(
            "m2_nomenclature_snapshot", {}
        ).get("complete", False),
        "english_naming_system_complete": audit.get("nomenclature", {}).get(
            "english_naming_complete", False
        ),
        "milestone_contract_valid": audit.get("milestone_contract", {}).get(
            "valid", False
        ),
        "translation_volume_plan_valid": audit.get(
            "translation_volume_plan", {}
        ).get("valid", False),
        "representative_pilot_valid": audit.get("pilot_approval", {}).get(
            "valid", False
        ),
        "representative_pilot_complete": audit.get("pilot_approval", {}).get(
            "complete", False
        ),
        "style_freeze_valid": audit.get("style_freeze", {}).get("valid", False),
        "style_freeze_complete": audit.get("style_freeze", {}).get(
            "complete", False
        ),
    }
    blockers = [name for name, passed in machine_checks.items() if not passed]
    blockers.extend(name for name, passed in decisions.items() if not passed)
    blockers.extend(
        f"artifact_lock_drift:{name}"
        for name, passed in artifact_locks["verified"].items()
        if decisions[name] and not passed
    )
    milestone_m4_state = (
        pretranslation.get("rows", {}).get("M4", {}).get("state")
        if pretranslation is not None
        else None
    )
    ready = (
        milestone_m4_state == "accepted" and not blockers
        if milestone_m4_state is not None
        else not blockers
    )
    if milestone_m4_state is not None and not ready:
        blockers.append(f"milestone:M4:{milestone_m4_state}")
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "ready_for_full_translation": ready,
        "formal_entry_milestone": "M4",
        "formal_entry_milestone_state": milestone_m4_state,
        "machine_checks": machine_checks,
        "editorial_decisions": decisions,
        "artifact_locks": artifact_locks,
        "blockers": blockers,
    }


@_with_nomenclature_receipt_context
def validate_editorial_legacy_baseline() -> dict[str, Any]:
    """Revalidate inherited M0-M4 literary acceptance without writes or readiness.

    For literary baseline migration, not new acceptance or construction entry.
    Reports, accepted flags and validator callbacks cannot be supplied by the
    caller. Historical validators read original evidence paths, never a current
    view. Rebuildable indexes and whole-build fingerprints are not literary
    evidence. Complete frozen-read-set capture and drift verification belong to
    the enclosing migration capture operation; this function does not prove them.
    """
    purpose = "legacy-literary-migration"
    config = load_config()
    baseline_manifest = validate_baseline_manifest(config)
    _, source_text, original_lines, source_stats = read_and_validate_baseline(config)
    records, patch_log = apply_patches(original_lines, config)
    critical_text = "\r\n".join(record.text for record in records) + "\r\n"
    critical_bytes = critical_text.encode("utf-8")
    corpus = segment_corpus(records, original_lines, config)
    contract = validate_milestone_contract()
    volume_plan = validate_translation_volume_plan(corpus)
    if not volume_plan["valid"]:
        raise PipelineError(
            "Translation volume plan validation failed: "
            + "; ".join(volume_plan["errors"][:5]), report=volume_plan,
        )
    audit = build_audit(source_stats, critical_bytes, critical_text, corpus, patch_log)
    critical_sha256 = audit["critical"]["sha256"]
    audit["termbase"] = validate_termbase(
        config, corpus, source_text, original_lines, records,
    )
    receipts = validate_task_receipts()
    audit["task_receipts"] = {
        "valid": bool(receipts["valid"]),
        "receipt_count": int(receipts["receipt_count"]),
        "accepted_chains": int(receipts["accepted_chains"]),
        "m0_project_chain": resolve_m0_foundation_chain(audit, receipts),
        "m0_subject_sha256": m0_foundation_subject_sha256(audit),
        "errors": receipts["errors"],
    }
    audit["chinese_alignment"] = validate_chinese_alignment(corpus)
    nomenclature = validate_nomenclature(corpus, critical_sha256)
    audit["nomenclature"] = nomenclature
    audit["m2_nomenclature"] = validate_nomenclature(
        corpus, critical_sha256, _chinese_only=True,
    )
    audit["m2_nomenclature_snapshot"] = validate_m2_nomenclature_snapshot(
        audit["m2_nomenclature"], critical_sha256,
    )
    audit["m3_naming_snapshot"] = validate_m3_naming_snapshot(nomenclature, critical_sha256)
    audit["milestone_contract"] = {
        "valid": True, "plan_id": contract["plan_id"],
        "sha256": sha256_bytes(MILESTONE_CONTRACT_PATH.read_bytes()),
    }
    audit["translation_volume_plan"] = {
        "valid": True, "rows": len(volume_plan["rows"]),
        "sha256": sha256_bytes(TRANSLATION_VOLUME_PLAN_PATH.read_bytes()),
    }
    pretranslation = compute_pretranslation_milestones(
        audit, contract, volume_plan, purpose=purpose,
    )
    if nomenclature.get("english_work_started") and not all(
        pretranslation["rows"][stage]["state"] == "accepted" for stage in ("M1", "M2")
    ):
        if _canonical_m2_snapshot_is_reopened(
            nomenclature_dir=NOMENCLATURE_DIR, snapshot_path=M2_NOMENCLATURE_SNAPSHOT_PATH,
            snapshot_status=audit["m2_nomenclature_snapshot"].get("status"),
        ):
            if M2_REOPENED_ENGLISH_HISTORY_WARNING not in nomenclature["warnings"]:
                nomenclature["warnings"].append(M2_REOPENED_ENGLISH_HISTORY_WARNING)
        else:
            message = ("English N2-N4 records are forbidden until both M1 Chinese alignment "
                       "and M2 Chinese nomenclature research are accepted")
            if message not in nomenclature["errors"]:
                nomenclature["errors"].append(message)
            nomenclature["valid"] = False
        nomenclature["english_naming_complete"] = False
        pretranslation = compute_pretranslation_milestones(
            audit, contract, volume_plan, purpose=purpose,
        )
    pilot_entry = pretranslation["rows"]["M3"]["state"] == "accepted"
    pilot = validate_pilot_approval(corpus, critical_sha256, entry_authorized=pilot_entry)
    style = validate_style_freeze(entry_authorized=pilot_entry, pilot_report=pilot)
    audit["pilot_approval"], audit["style_freeze"] = pilot, style
    pretranslation = compute_pretranslation_milestones(
        audit, contract, volume_plan, pilot_report=pilot, style_report=style,
        purpose=purpose,
    )
    report_names = (
        "termbase", "task_receipts", "chinese_alignment", "nomenclature", "m2_nomenclature",
        "m2_nomenclature_snapshot", "m3_naming_snapshot", "pilot_approval",
        "style_freeze",
    )
    validation_checks = {name: audit[name].get("valid") is True for name in report_names}
    validation_checks["foundation_machine_checks"] = pretranslation["rows"]["M0"]["machine_pass"]
    completion_checks = {
        "M1": audit["chinese_alignment"].get("complete_for_translation") is True,
        "M2": (audit["m2_nomenclature"].get("chinese_research_complete") is True
               and audit["m2_nomenclature_snapshot"].get("complete") is True),
        "M3": (nomenclature.get("english_naming_complete") is True
               and audit["m3_naming_snapshot"].get("complete") is True),
        "M4": pilot.get("complete") is True and style.get("complete") is True,
    }
    states = {stage: pretranslation["rows"][stage]["state"] for stage in ("M0", "M1", "M2", "M3", "M4")}
    stage_accepted = {stage: state == "accepted" for stage, state in states.items()}
    stage_blockers = {
        stage: pretranslation["rows"][stage]["blockers"]
        for stage, accepted in stage_accepted.items() if not accepted
    }
    decisions, locks = pretranslation["decisions"], pretranslation["artifact_locks"]
    gate_blockers = [f"decision:{name}" for name, value in decisions.items() if value is not True]
    gate_blockers.extend(
        f"artifact_lock:{name}" for name, value in decisions.items()
        if value is True and locks["verified"].get(name) is not True
    )
    valid = all(validation_checks.values())
    complete = valid and all(completion_checks.values())
    accepted = complete and all(stage_accepted.values()) and not gate_blockers
    blockers = list(dict.fromkeys([
        *(f"validation:{name}" for name, passed in validation_checks.items() if not passed),
        *(f"completion:{stage}" for stage, passed in completion_checks.items() if not passed),
        *(f"{stage}:{reason}" for stage, reasons in stage_blockers.items() for reason in reasons),
        *gate_blockers,
    ]))
    return {
        "schema_version": 1, "scope": "legacy-literary-acceptance-M0-M4", "purpose": purpose,
        "valid": valid, "complete": complete, "accepted": accepted,
        "acceptance_kind": "inherited-literary-only", "construction_authorized": False,
        "full_build_readiness": "not-evaluated", "frozen_read_set_verified": False,
        "critical_sha256": critical_sha256,
        "validation_checks": validation_checks, "completion_checks": completion_checks,
        "stage_states": states, "stage_accepted": stage_accepted,
        "stage_blockers": stage_blockers, "blockers": blockers,
        "errors": [name for name, passed in validation_checks.items() if not passed],
        "baseline_manifest": baseline_manifest, "milestone_contract": contract,
        "translation_volume_plan": volume_plan, "receipt_registry": receipts,
        "audit": audit, "pretranslation": pretranslation,
        "gate_evidence": {"decisions": decisions, "artifact_locks": locks},
    }


def run_build(*, quiet: bool = False) -> tuple[dict[str, Any], Corpus]:
    config = load_config()
    validate_baseline_manifest(config)
    input_fingerprint = build_input_fingerprint(config)
    corpus_input_fingerprint = corpus_search_input_fingerprint(config)
    raw, source_text, original_lines, source_stats = read_and_validate_baseline(config)
    del raw
    records, patch_log = apply_patches(original_lines, config)
    critical_text = "\r\n".join(record.text for record in records) + "\r\n"
    critical_bytes = critical_text.encode("utf-8")
    corpus = segment_corpus(records, original_lines, config)
    # Reject cheap source/contract drift before heavy validation or generated writes.
    milestone_contract = validate_milestone_contract()
    volume_plan = validate_translation_volume_plan(corpus)
    if not volume_plan["valid"]:
        raise PipelineError(
            "Translation volume plan validation failed: "
            + "; ".join(volume_plan["errors"][:5]),
            report=volume_plan,
        )
    build_dir = ROOT / config["build_dir"]
    termbase_report = validate_termbase(
        config,
        corpus,
        source_text,
        original_lines,
        records,
    )
    write_json(build_dir / "reports" / "termbase-audit.json", termbase_report)
    atomic_write_text(
        build_dir / "reports" / "termbase-audit.md",
        termbase_audit_markdown(termbase_report),
    )
    audit = build_audit(source_stats, critical_bytes, critical_text, corpus, patch_log)
    audit["termbase"] = termbase_report
    task_receipts = validate_task_receipts()
    foundation_subject_sha256 = m0_foundation_subject_sha256(audit)
    audit["task_receipts"] = {
        "valid": bool(task_receipts["valid"]),
        "receipt_count": int(task_receipts["receipt_count"]),
        "accepted_chains": int(task_receipts["accepted_chains"]),
        "m0_project_chain": resolve_m0_foundation_chain(audit, task_receipts),
        "m0_subject_sha256": foundation_subject_sha256,
        "errors": task_receipts["errors"],
    }
    chinese_alignment = validate_chinese_alignment(corpus)
    audit["chinese_alignment"] = {
        key: value for key, value in chinese_alignment.items() if key != "scopes"
    }
    nomenclature_report = validate_nomenclature(
        corpus,
        audit["critical"]["sha256"],
    )
    audit["nomenclature"] = nomenclature_report
    m2_nomenclature_report = validate_nomenclature(
        corpus,
        audit["critical"]["sha256"],
        _chinese_only=True,
    )
    audit["m2_nomenclature"] = m2_nomenclature_report
    audit["m2_nomenclature_snapshot"] = validate_m2_nomenclature_snapshot(
        m2_nomenclature_report,
        audit["critical"]["sha256"],
    )
    audit["m3_naming_snapshot"] = validate_m3_naming_snapshot(
        nomenclature_report,
        audit["critical"]["sha256"],
    )
    audit["milestone_contract"] = {
        "valid": True,
        "plan_id": milestone_contract["plan_id"],
        "sha256": sha256_bytes(MILESTONE_CONTRACT_PATH.read_bytes()),
    }
    audit["translation_volume_plan"] = {
        "valid": True,
        "rows": len(volume_plan["rows"]),
        "sha256": sha256_bytes(TRANSLATION_VOLUME_PLAN_PATH.read_bytes()),
    }
    metadata_source = build_metadata_source(corpus)
    atomic_write_bytes(build_dir / "zh-critical.txt", critical_bytes)
    write_jsonl(build_dir / "manifests" / "volumes.jsonl", (asdict(v) for v in corpus.volumes))
    write_jsonl(
        build_dir / "manifests" / "source-units.jsonl",
        (asdict(unit) for unit in corpus.units),
    )
    write_jsonl(
        build_dir / "manifests" / "paragraphs.jsonl",
        (asdict(paragraph) for paragraph in corpus.paragraphs),
    )
    write_jsonl(
        build_dir / "manifests" / "paratext.jsonl",
        (asdict(paragraph) for paragraph in corpus.paratext_paragraphs),
    )
    write_json(build_dir / "manifests" / "metadata-source.json", metadata_source)
    atomic_write_text(
        build_dir / "manifests" / "zh-review-template.tsv",
        chinese_alignment_template(chinese_alignment),
    )
    atomic_write_text(
        build_dir / "manifests" / "nomenclature-seed-obligations.tsv",
        nomenclature_seed_template(m2_nomenclature_report),
    )
    atomic_write_text(
        build_dir / "manifests" / "n0-inventory-template.tsv",
        n0_inventory_template({"scopes": chinese_alignment_scopes(corpus)}),
    )
    write_jsonl(build_dir / "manifests" / "patch-log.jsonl", patch_log)
    expected_search_documents = (
        len(corpus.paratext_paragraphs)
        + len(corpus.volumes)
        + len(corpus.units)
        + len(corpus.paragraphs)
    )
    create_sqlite_index(
        build_dir / "corpus.sqlite3",
        corpus,
        audit,
        audit["critical"]["sha256"],
        input_fingerprint,
        corpus_input_fingerprint=corpus_input_fingerprint,
    )
    audit["search_index"] = inspect_search_index(
        build_dir / "corpus.sqlite3",
        expected_input_fingerprint=input_fingerprint,
        expected_critical_sha256=audit["critical"]["sha256"],
        expected_source_units=len(corpus.units),
        expected_paragraphs=len(corpus.paragraphs),
        expected_search_documents=expected_search_documents,
    )
    if not audit["search_index"]["valid"]:
        raise PipelineError(
            f"New search index failed verification: {audit['search_index']['errors']}"
        )
    pretranslation = compute_pretranslation_milestones(
        audit,
        milestone_contract,
        volume_plan,
    )
    m1_accepted = pretranslation["rows"]["M1"]["state"] == "accepted"
    m2_accepted = pretranslation["rows"]["M2"]["state"] == "accepted"
    if nomenclature_report.get("english_work_started") and not (
        m1_accepted and m2_accepted
    ):
        historical_english_rows_after_reopen = _canonical_m2_snapshot_is_reopened(
            nomenclature_dir=NOMENCLATURE_DIR,
            snapshot_path=M2_NOMENCLATURE_SNAPSHOT_PATH,
            snapshot_status=audit["m2_nomenclature_snapshot"].get("status"),
        )
        if historical_english_rows_after_reopen:
            stage_warning = M2_REOPENED_ENGLISH_HISTORY_WARNING
            if stage_warning not in nomenclature_report["warnings"]:
                nomenclature_report["warnings"].append(stage_warning)
            nomenclature_report["english_naming_complete"] = False
        else:
            stage_error = (
                "English N2-N4 records are forbidden until both M1 Chinese alignment "
                "and M2 Chinese nomenclature research are accepted"
            )
            if stage_error not in nomenclature_report["errors"]:
                nomenclature_report["errors"].append(stage_error)
            nomenclature_report["valid"] = False
            nomenclature_report["english_naming_complete"] = False
            audit["nomenclature"] = nomenclature_report
            pretranslation = compute_pretranslation_milestones(
                audit,
                milestone_contract,
                volume_plan,
            )
    pilot_entry_authorized = (
        pretranslation["rows"]["M3"]["state"] == "accepted"
    )
    pilot_report = validate_pilot_approval(
        corpus,
        audit["critical"]["sha256"],
        entry_authorized=pilot_entry_authorized,
    )
    style_report = validate_style_freeze(
        entry_authorized=pilot_entry_authorized,
        pilot_report=pilot_report,
    )
    audit["pilot_approval"] = pilot_report
    audit["style_freeze"] = style_report
    pretranslation = compute_pretranslation_milestones(
        audit,
        milestone_contract,
        volume_plan,
        pilot_report=pilot_report,
        style_report=style_report,
    )
    formal_entry_authorized = (
        pretranslation["rows"]["M4"]["state"] == "accepted"
    )
    audit["translation_qa"] = validate_translation_units(
        corpus,
        pilot_entry_authorized=pilot_entry_authorized,
        formal_entry_authorized=formal_entry_authorized,
    )
    metadata_qa = validate_metadata_translation(
        metadata_source,
        pilot_entry_authorized=pilot_entry_authorized,
        formal_entry_authorized=formal_entry_authorized,
    )
    audit["translation_qa"]["metadata"] = metadata_qa
    delivery_state = validate_delivery_gate()
    m5_historical = bool(
        delivery_state["decisions"]["full_draft_accepted"]
        and delivery_state["artifact_locks"]["verified"]["full_draft_accepted"]
    )
    work_packages = validate_translation_work_packages(
        corpus,
        volume_plan,
        metadata_source,
        audit["translation_qa"],
        metadata_qa,
        m5_historical=m5_historical,
    )
    audit["translation_qa"]["work_packages"] = work_packages
    audit["translation_qa"]["valid"] = (
        audit["translation_qa"]["valid"]
        and metadata_qa["valid"]
        and work_packages["valid"]
    )
    audit["translation_issues"] = validate_translation_issues(corpus)
    milestone_report = evaluate_milestones(
        audit,
        corpus,
        milestone_contract,
        volume_plan,
        pretranslation,
        input_fingerprint=input_fingerprint,
    )
    write_json(build_dir / "reports" / "source-audit.json", audit)
    write_json(build_dir / "reports" / "termbase-audit.json", termbase_report)
    write_json(
        build_dir / "reports" / "translation-qa.json", audit["translation_qa"]
    )
    write_json(
        build_dir / "reports" / "translation-issues-qa.json",
        audit["translation_issues"],
    )
    write_json(
        build_dir / "reports" / "chinese-alignment-qa.json",
        audit["chinese_alignment"],
    )
    write_json(
        build_dir / "reports" / "nomenclature-qa.json",
        nomenclature_report,
    )
    atomic_write_text(
        build_dir / "reports" / "source-audit.md", audit_markdown(audit)
    )
    atomic_write_text(
        build_dir / "reports" / "termbase-audit.md",
        termbase_audit_markdown(termbase_report),
    )
    atomic_write_text(
        build_dir / "reports" / "chinese-alignment-qa.md",
        chinese_alignment_markdown(chinese_alignment),
    )
    atomic_write_text(
        build_dir / "reports" / "nomenclature-qa.md",
        nomenclature_markdown(nomenclature_report, m2_report=m2_nomenclature_report),
    )
    write_json(build_dir / "reports" / "milestones.json", milestone_report)
    atomic_write_text(
        build_dir / "reports" / "milestones.md",
        milestones_markdown(milestone_report),
    )
    gate = evaluate_gate(audit, pretranslation)
    write_json(build_dir / "reports" / "pretranslation-gate.json", gate)
    run_manifest = {
        "generated_at": audit["generated_at"],
        "source_sha256": audit["source"]["sha256"],
        "critical_sha256": audit["critical"]["sha256"],
        "volumes": len(corpus.volumes),
        "source_units": len(corpus.units),
        "paragraphs": len(corpus.paragraphs),
        "paratext_paragraphs": len(corpus.paratext_paragraphs),
        "search_documents": expected_search_documents,
        "patch_records": len(patch_log),
        "termbase_valid": termbase_report["valid"],
        "legacy_candidate_audit": termbase_report["legacy_candidate_audit"],
        "chinese_alignment_valid": chinese_alignment["valid"],
        "chinese_alignment_final_scopes": chinese_alignment["final_scope_count"],
        "chinese_alignment_total_scopes": chinese_alignment["scope_total"],
        "nomenclature_valid": nomenclature_report["valid"],
        "nomenclature_items": nomenclature_report["item_count"],
        "chinese_nomenclature_complete": m2_nomenclature_report[
            "chinese_research_complete"
        ],
        "english_naming_complete": nomenclature_report["english_naming_complete"],
        "gate_ready": gate["ready_for_full_translation"],
        "formal_translation_entry_authorized": milestone_report[
            "formal_translation_entry_authorized"
        ],
        "project_complete": milestone_report["project_complete"],
        "milestone_states": {
            row["milestone_id"]: row["state"]
            for row in milestone_report["milestones"]
        },
        "input_fingerprint": input_fingerprint,
        "source_audit_sha256": sha256_bytes(
            (build_dir / "reports" / "source-audit.json").read_bytes()
        ),
        "termbase_audit_sha256": sha256_bytes(
            (build_dir / "reports" / "termbase-audit.json").read_bytes()
        ),
        "chinese_alignment_audit_sha256": sha256_bytes(
            (build_dir / "reports" / "chinese-alignment-qa.json").read_bytes()
        ),
        "nomenclature_audit_sha256": sha256_bytes(
            (build_dir / "reports" / "nomenclature-qa.json").read_bytes()
        ),
        "translation_qa_sha256": sha256_bytes(
            (build_dir / "reports" / "translation-qa.json").read_bytes()
        ),
        "translation_issues_qa_sha256": sha256_bytes(
            (build_dir / "reports" / "translation-issues-qa.json").read_bytes()
        ),
        "pretranslation_gate_sha256": sha256_bytes(
            (build_dir / "reports" / "pretranslation-gate.json").read_bytes()
        ),
        "milestones_report_sha256": sha256_bytes(
            (build_dir / "reports" / "milestones.json").read_bytes()
        ),
    }
    write_json(build_dir / "runs" / "latest.json", run_manifest)
    if not quiet:
        print(
            "构建完成："
            f"{len(corpus.volumes)} 卷 / {len(corpus.units)} 单元 / "
            f"{len(corpus.paragraphs)} 段；critical SHA-256 "
            f"{audit['critical']['sha256']}"
        )
        print(f"审计报告：{build_dir / 'reports' / 'source-audit.md'}")
        print(f"术语审计：{build_dir / 'reports' / 'termbase-audit.md'}")
        print(f"检索库：{build_dir / 'corpus.sqlite3'}")
        if not gate["ready_for_full_translation"]:
            print(f"全面翻译闸门未通过：{len(gate['blockers'])} 个未决项。")
    return audit, corpus


def assemble_m1_alignment_ledger(
    corpus: Corpus,
    *,
    output_path: Path = CHINESE_REVIEW_STATUS_PATH,
) -> dict[str, Any]:
    """Assemble the final M1 ledger only from complete, accepted batch chains.

    No formal ledger write occurs until every deterministic batch has passed
    its exact producer, counter-review, adjudication, subject, and locked-input
    checks and the assembled candidate itself passes the normal M1 validator.
    """
    receipts = validate_task_receipts()
    if not receipts["valid"]:
        raise PipelineError(
            "Cannot assemble M1 from an invalid receipt registry: "
            + "; ".join(receipts["errors"][:5])
        )
    by_id = receipts["by_id"]
    prior_notes_by_scope: dict[str, str] = {}
    if output_path.exists():
        with output_path.open("r", encoding="utf-8", newline="") as handle:
            prior_reader = csv.DictReader(handle, delimiter="\t")
            if list(prior_reader.fieldnames or []) == list(CHINESE_REVIEW_HEADER):
                prior_notes_by_scope = {
                    row["scope_id"]: row.get("notes", "") for row in prior_reader
                }
    scopes_by_id = {
        scope["scope_id"]: scope for scope in chinese_alignment_scopes(corpus)
    }
    batches = chinese_alignment_batches(corpus)
    assembled_rows: list[dict[str, str]] = []
    batch_errors: list[str] = []
    for batch in batches:
        batch_id = batch["batch_id"]
        adjudication_ids = [
            receipt_id
            for receipt_id, receipt in by_id.items()
            if receipt.get("role") == "adjudicator"
            and receipt.get("stage") == "M1"
            and receipt.get("scope_id") == batch_id
            and receipt.get("status") == "accepted"
        ]
        if len(adjudication_ids) != 1:
            batch_errors.append(
                f"{batch_id}: expected exactly one accepted adjudication, found {len(adjudication_ids)}"
            )
            continue
        adjudication_id = adjudication_ids[0]
        adjudication_receipt = by_id[adjudication_id]
        review_id = adjudication_receipt.get("review_of_receipt_id", "")
        review_receipt = by_id.get(review_id)
        producer_id = (
            review_receipt.get("review_of_receipt_id", "")
            if review_receipt is not None
            else ""
        )
        producer_receipt = by_id.get(producer_id)
        if review_receipt is None or producer_receipt is None:
            batch_errors.append(f"{batch_id}: accepted receipt does not resolve a full chain")
            continue
        dossier_path = producer_receipt.get("output_path", "")
        producer, producer_errors = _read_m1_json_artifact(
            dossier_path, label=f"{batch_id} producer dossier"
        )
        if producer_errors or producer is None:
            batch_errors.extend(f"{batch_id}: {error}" for error in producer_errors)
            continue
        scope_records = producer.get("scope_records")
        expected_scope_ids = list(batch["scope_ids"])
        record_errors: list[str] = []
        indexed_records = _records_by_declared_scope_set(
            scope_records,
            expected_scope_ids,
            label=f"{batch_id} producer scope_records",
            errors=record_errors,
        )
        if record_errors:
            batch_errors.extend(record_errors)
            continue
        candidate_batch_rows: dict[str, dict[str, str]] = {}
        malformed_record = False
        for scope_id in expected_scope_ids:
            _, record = indexed_records[scope_id]
            review_status = record.get("review_status")
            issue_ids = record.get("issue_ids")
            if review_status not in CHINESE_REVIEW_FINAL_STATUSES:
                batch_errors.append(
                    f"{batch_id}/{scope_id}: producer status must be final before assembly"
                )
                malformed_record = True
                break
            if not isinstance(issue_ids, list) or not all(
                isinstance(issue_id, str) and issue_id.strip()
                for issue_id in issue_ids
            ):
                batch_errors.append(
                    f"{batch_id}/{scope_id}: producer issue_ids must be a list of non-empty strings"
                )
                malformed_record = True
                break
            if len(issue_ids) != len(set(issue_ids)):
                batch_errors.append(
                    f"{batch_id}/{scope_id}: producer issue_ids contain duplicates"
                )
                malformed_record = True
                break
            scope = scopes_by_id[scope_id]
            notes = record.get("notes")
            candidate_batch_rows[scope_id] = {
                **scope,
                "review_status": review_status,
                "producer_receipt_id": producer_id,
                "review_receipt_id": review_id,
                "adjudication_receipt_id": adjudication_id,
                "dossier_path": dossier_path,
                "updated_at": adjudication_receipt["created_at"],
                "issue_ids": ";".join(issue_ids),
                "notes": notes if isinstance(notes, str) else "",
            }
            # The readable producer dossier may append a relock explanation to
            # its own scope record while deliberately retaining the concise
            # already-adjudicated ledger note in the governed subject.  Keep
            # those two literary surfaces separate when the producer's locked
            # scope hash proves that this is the intended projection.
            candidate = candidate_batch_rows[scope_id]
            locked_scope_subject = record.get("scope_subject_sha256")
            if (
                governed_subject_sha256(candidate, exclude_status=False)
                != locked_scope_subject
                and scope_id in prior_notes_by_scope
            ):
                with_prior_note = {**candidate, "notes": prior_notes_by_scope[scope_id]}
                if (
                    governed_subject_sha256(with_prior_note, exclude_status=False)
                    == locked_scope_subject
                ):
                    candidate_batch_rows[scope_id] = with_prior_note
        if malformed_record:
            continue
        subject_sha256 = chinese_alignment_batch_subject_sha256(
            expected_scope_ids, candidate_batch_rows
        )
        errors = validate_receipt_chain(
            receipts,
            producer_receipt_id=producer_id,
            review_receipt_id=review_id,
            adjudication_receipt_id=adjudication_id,
            stage="M1",
            scope_id=batch_id,
            dossier_path=dossier_path,
            subject_sha256=subject_sha256,
        )
        if not errors:
            errors.extend(
                validate_m1_alignment_batch_artifacts(
                    corpus,
                    batch=batch,
                    rows_by_scope=candidate_batch_rows,
                    receipts=receipts,
                    producer_receipt_id=producer_id,
                    review_receipt_id=review_id,
                    adjudication_receipt_id=adjudication_id,
                    dossier_path=dossier_path,
                    subject_sha256=subject_sha256,
                )
            )
        if errors:
            batch_errors.extend(f"{batch_id}: {error}" for error in errors)
            continue
        assembled_rows.extend(candidate_batch_rows[scope_id] for scope_id in expected_scope_ids)
    if batch_errors:
        raise PipelineError(
            "M1 assembly failed before ledger write: " + "; ".join(batch_errors[:12])
        )
    expected_scope_count = len(scopes_by_id)
    if len(assembled_rows) != expected_scope_count:
        raise PipelineError(
            f"M1 assembly produced {len(assembled_rows)} rows, expected {expected_scope_count}"
        )
    text_lines = ["\t".join(CHINESE_REVIEW_HEADER)]
    text_lines.extend(
        "\t".join(row[field_name] for field_name in CHINESE_REVIEW_HEADER)
        for row in assembled_rows
    )
    candidate_text = "\n".join(text_lines) + "\n"
    staging_dir = ROOT / "build" / "staging"
    staging_dir.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            suffix=".tsv",
            prefix="m1-assembled-",
            dir=staging_dir,
            delete=False,
        ) as handle:
            handle.write(candidate_text)
            temporary_path = Path(handle.name)
        report = validate_chinese_alignment(corpus, status_path=temporary_path)
        if not report["valid"] or not report["complete_for_translation"]:
            raise PipelineError(
                "Assembled M1 candidate failed final validation: "
                + "; ".join(report["errors"][:12])
            )
        atomic_write_text(output_path, candidate_text)
        return report
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def command_m1_assemble(_: argparse.Namespace) -> int:
    config = load_config()
    _, _, lines, _ = read_and_validate_baseline(config)
    records, _ = apply_patches(lines, config)
    corpus = segment_corpus(records, lines, config)
    report = assemble_m1_alignment_ledger(corpus)
    print(
        f"M1 ledger assembled atomically: {report['final_scope_count']} scopes / "
        f"{report['final_batch_count']} batches"
    )
    return 0


def _read_exact_tsv_rows(
    path: Path,
    header: Sequence[str],
    *,
    label: str,
    require_rows: bool = False,
) -> list[dict[str, str]]:
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            raw_rows = list(csv.reader(handle, delimiter="\t"))
    except FileNotFoundError as exc:
        raise PipelineError(f"{label} is missing: {path}") from exc
    expected = tuple(header)
    if not raw_rows or tuple(raw_rows[0]) != expected:
        raise PipelineError(f"{label} header must be {list(expected)}")
    rows: list[dict[str, str]] = []
    for line_number, values in enumerate(raw_rows[1:], start=2):
        if len(values) != len(expected):
            raise PipelineError(
                f"{label}:{line_number} expected {len(expected)} fields"
            )
        rows.append(dict(zip(expected, values, strict=True)))
    if require_rows and not rows:
        raise PipelineError(f"{label} must contain at least one receipt row")
    return rows


def _tsv_rows_text(
    header: Sequence[str], rows: Sequence[dict[str, Any]]
) -> str:
    fields = tuple(header)
    lines = ["\t".join(fields)]
    for row_number, row in enumerate(rows, start=2):
        values: list[str] = []
        for field_name in fields:
            value = row.get(field_name, "")
            if not isinstance(value, str):
                raise PipelineError(
                    f"TSV row {row_number} field {field_name} must be a string"
                )
            if any(character in value for character in ("\t", "\r", "\n")):
                raise PipelineError(
                    f"TSV row {row_number} field {field_name} contains a delimiter or newline"
                )
            values.append(value)
        lines.append("\t".join(values))
    return "\n".join(lines) + "\n"


def _atomic_replace_file_set(
    payloads: dict[Path, bytes],
    *,
    verify: Callable[[], None] | None = None,
) -> None:
    """Replace a validated file set, rolling back an in-process failure."""
    originals = {
        path: path.read_bytes() if path.exists() else None for path in payloads
    }
    temporary_paths: dict[Path, Path] = {}
    replaced: list[Path] = []
    try:
        for path, payload in payloads.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            fd, temporary_name = tempfile.mkstemp(
                prefix=f".{path.name}.", dir=path.parent
            )
            temporary_path = Path(temporary_name)
            temporary_paths[path] = temporary_path
            with os.fdopen(fd, "wb") as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
        for path in payloads:
            os.replace(temporary_paths[path], path)
            replaced.append(path)
        if verify is not None:
            verify()
    except Exception:
        for path in reversed(replaced):
            original = originals[path]
            if original is None:
                path.unlink(missing_ok=True)
            else:
                atomic_write_bytes(path, original)
        raise
    finally:
        for temporary_path in temporary_paths.values():
            temporary_path.unlink(missing_ok=True)


def _m2_repair_stale_prestate(
    snapshot_document: dict[str, Any],
    snapshot_report: dict[str, Any],
    receipts: dict[str, Any],
    critical_sha256: str,
    *,
    allowed_prior_critical_sha256: str | None = None,
) -> dict[str, Any]:
    """Resolve the exact governance reopen behind a formerly captured M2 snapshot.

    A stale status alone is not repair authority.  The snapshot must retain its
    complete capture metadata and exact historical PROJECT chain, and its notes
    must link one valid ``PROJECT-M3-INTEGRITY`` rework adjudication.  Only M2
    chains wholly lifecycle-closed by that same adjudication become eligible for
    append-only replacement.
    """
    if not receipts.get("valid"):
        raise PipelineError("M2 repair requires a valid formal receipt registry")
    if not snapshot_report.get("valid"):
        raise PipelineError("M2 repair requires a structurally valid M2 snapshot")
    if snapshot_document.get("status") != "stale":
        raise PipelineError(
            "M2 repair requires an explicitly stale formerly captured M2 snapshot"
        )

    captured_fields = (
        "source_critical_sha256",
        "chinese_projection_sha256",
        "producer_receipt_id",
        "review_receipt_id",
        "adjudication_receipt_id",
        "dossier_path",
        "captured_at",
    )
    missing_capture_fields = [
        field_name
        for field_name in captured_fields
        if not isinstance(snapshot_document.get(field_name), str)
        or not snapshot_document[field_name].strip()
    ]
    if missing_capture_fields:
        raise PipelineError(
            "M2 repair stale snapshot does not retain complete capture evidence: "
            + ", ".join(missing_capture_fields)
        )
    if (
        snapshot_document["source_critical_sha256"] != critical_sha256
        and snapshot_document["source_critical_sha256"]
        != allowed_prior_critical_sha256
    ):
        raise PipelineError(
            "M2 repair cannot cross a critical-text change; repair M1/source provenance first"
        )
    if not isinstance(snapshot_document.get("scope_count"), int) or snapshot_document[
        "scope_count"
    ] <= 0:
        raise PipelineError("M2 repair stale snapshot must retain a positive scope_count")
    if not isinstance(snapshot_document.get("item_count"), int) or snapshot_document[
        "item_count"
    ] <= 0:
        raise PipelineError("M2 repair stale snapshot must retain a positive item_count")
    captured_at = _parse_timezone_aware_iso8601(snapshot_document["captured_at"])
    if captured_at is None:
        raise PipelineError(
            "M2 repair stale snapshot captured_at must remain timezone-aware ISO-8601"
        )

    by_id = receipts["by_id"]
    snapshot_ids = (
        snapshot_document["producer_receipt_id"],
        snapshot_document["review_receipt_id"],
        snapshot_document["adjudication_receipt_id"],
    )
    snapshot_rows = [by_id.get(receipt_id) for receipt_id in snapshot_ids]
    if any(row is None for row in snapshot_rows):
        raise PipelineError(
            "M2 repair stale snapshot does not resolve its historical PROJECT chain"
        )
    snapshot_producer, snapshot_review, snapshot_adjudication = snapshot_rows
    assert (
        snapshot_producer is not None
        and snapshot_review is not None
        and snapshot_adjudication is not None
    )
    if [row["role"] for row in snapshot_rows] != [
        "producer",
        "counter-reviewer",
        "adjudicator",
    ]:
        raise PipelineError("M2 repair stale snapshot receipt roles are invalid")
    if any(
        row["stage"] != "M2" or row["scope_id"] != "PROJECT"
        for row in snapshot_rows
    ):
        raise PipelineError("M2 repair stale snapshot chain is not M2/PROJECT")
    if (
        snapshot_review["review_of_receipt_id"] != snapshot_ids[0]
        or snapshot_adjudication["review_of_receipt_id"] != snapshot_ids[1]
    ):
        raise PipelineError("M2 repair stale snapshot receipt edges are invalid")
    if any(row["status"] != "stale" for row in snapshot_rows):
        raise PipelineError(
            "M2 repair historical snapshot chain must be wholly lifecycle-closed as stale"
        )
    if len({row["task_id"] for row in snapshot_rows}) != 3:
        raise PipelineError(
            "M2 repair historical snapshot chain does not retain three distinct Codex tasks"
        )
    if snapshot_producer["output_path"] != snapshot_document["dossier_path"]:
        raise PipelineError(
            "M2 repair stale snapshot dossier_path no longer identifies its producer output"
        )
    if (
        snapshot_producer["input_sha256"]
        != snapshot_document["chinese_projection_sha256"]
    ):
        raise PipelineError(
            "M2 repair stale snapshot is not bound to its captured Chinese projection"
        )
    adjudication_created_at = snapshot_adjudication.get("_created_at_datetime")
    if (
        isinstance(adjudication_created_at, datetime)
        and captured_at < adjudication_created_at
    ):
        raise PipelineError("M2 repair stale snapshot predates its historical adjudication")

    snapshot_note_receipts = set(
        re.findall(r"RCP-[0-9]{8}-[0-9]{4}", snapshot_document.get("notes", ""))
    )
    reopen_ids = [
        receipt_id
        for receipt_id in snapshot_note_receipts
        if (
            (row := by_id.get(receipt_id)) is not None
            and row["stage"] == "M3"
            and row["scope_id"] == "PROJECT-M3-INTEGRITY"
            and row["role"] == "adjudicator"
            and row["status"] == "rework-required"
        )
    ]
    if len(reopen_ids) != 1:
        raise PipelineError(
            "M2 repair stale snapshot must link exactly one PROJECT-M3-INTEGRITY rework adjudication"
        )
    reopen_id = reopen_ids[0]
    reopen_adjudication = by_id[reopen_id]
    reopen_review_id = reopen_adjudication["review_of_receipt_id"]
    reopen_review = by_id.get(reopen_review_id)
    reopen_producer_id = (
        reopen_review["review_of_receipt_id"] if reopen_review is not None else ""
    )
    reopen_producer = by_id.get(reopen_producer_id)
    if reopen_review is None or reopen_producer is None:
        raise PipelineError("M2 repair integrity reopen does not resolve a complete chain")
    reopen_errors = validate_receipt_chain(
        receipts,
        producer_receipt_id=reopen_producer_id,
        review_receipt_id=reopen_review_id,
        adjudication_receipt_id=reopen_id,
        stage="M3",
        scope_id="PROJECT-M3-INTEGRITY",
        dossier_path=reopen_producer["output_path"],
        adjudication_status="rework-required",
    )
    if reopen_errors:
        raise PipelineError(
            "M2 repair integrity reopen chain is invalid: "
            + "; ".join(reopen_errors[:8])
        )
    reopen_created_at = reopen_adjudication.get("_created_at_datetime")
    if isinstance(reopen_created_at, datetime) and reopen_created_at < captured_at:
        raise PipelineError("M2 repair integrity reopen predates the captured snapshot")
    active_m3_adjudications = sorted(
        receipt_id
        for receipt_id, row in by_id.items()
        if row["stage"] == "M3"
        and row["role"] == "adjudicator"
        and row["status"] == "accepted"
    )
    if active_m3_adjudications:
        raise PipelineError(
            "M2 repair requires all downstream M3 acceptance to remain inactive: "
            + ", ".join(active_m3_adjudications[:8])
        )

    preclosed_chains: dict[str, frozenset[str]] = {}
    for adjudication_id, adjudication in by_id.items():
        if not (
            adjudication["stage"] == "M2"
            and adjudication["role"] == "adjudicator"
            and adjudication["status"] == "stale"
            and reopen_id
            in set(
                re.findall(
                    r"RCP-[0-9]{8}-[0-9]{4}", adjudication.get("notes", "")
                )
            )
        ):
            continue
        review_id = adjudication["review_of_receipt_id"]
        review = by_id.get(review_id)
        producer_id = review["review_of_receipt_id"] if review is not None else ""
        producer = by_id.get(producer_id)
        if review is None or producer is None:
            raise PipelineError(
                f"M2 repair preclosed chain {adjudication_id} is incomplete"
            )
        chain_rows = (producer, review, adjudication)
        if [row["role"] for row in chain_rows] != [
            "producer",
            "counter-reviewer",
            "adjudicator",
        ] or any(
            row["stage"] != "M2"
            or row["scope_id"] != adjudication["scope_id"]
            or row["status"] != "stale"
            or reopen_id
            not in set(
                re.findall(r"RCP-[0-9]{8}-[0-9]{4}", row.get("notes", ""))
            )
            for row in chain_rows
        ):
            raise PipelineError(
                f"M2 repair scope {adjudication['scope_id']} was not wholly preclosed by {reopen_id}"
            )
        if len({row["task_id"] for row in chain_rows}) != 3:
            raise PipelineError(
                f"M2 repair preclosed scope {adjudication['scope_id']} lacks three distinct Codex tasks"
            )
        scope_id = adjudication["scope_id"]
        if scope_id in preclosed_chains:
            raise PipelineError(
                f"M2 repair integrity reopen links multiple stale chains for scope {scope_id}"
            )
        preclosed_chains[scope_id] = frozenset(
            (producer_id, review_id, adjudication_id)
        )
    if "PROJECT" not in preclosed_chains:
        raise PipelineError(
            "M2 repair integrity reopen does not preclose the captured PROJECT chain"
        )
    if preclosed_chains["PROJECT"] != frozenset(snapshot_ids):
        raise PipelineError(
            "M2 repair integrity reopen PROJECT chain differs from the captured snapshot chain"
        )
    return {
        "reopen_adjudication_receipt_id": reopen_id,
        "preclosed_chains": preclosed_chains,
        "preclosed_scopes": set(preclosed_chains),
    }


def _validate_m2_accidental_prewrite_incident(
    incident_manifest_path: Path,
    current_report: dict[str, Any],
    critical_sha256: str,
    *,
    enforce_current_boundary: bool = True,
) -> dict[str, Any]:
    """Validate the one recorded M2 prewrite incident byte-for-byte.

    This is intentionally not a general ``allow_invalid`` route.  Recovery is
    available only while the repository still matches the immutable incident
    record, including its complete leaked file bundle and exact validator-error
    multiset.  A successful repair consumes that state: a repeated invocation
    no longer matches the leaked bundle and is refused.
    """

    resolved_path = incident_manifest_path.resolve()
    if resolved_path != M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH.resolve():
        raise PipelineError(
            "M2 accidental-prewrite recovery supports only the recorded incident path"
        )
    manifest_bytes = resolved_path.read_bytes()
    if sha256_bytes(manifest_bytes) != M2_ACCIDENTAL_PREWRITE_INCIDENT_SHA256:
        raise PipelineError("M2 accidental-prewrite incident manifest hash has drifted")
    manifest = load_json(resolved_path)

    def require_keys(value: Any, expected: set[str], *, label: str) -> dict[str, Any]:
        if not isinstance(value, dict) or set(value) != expected:
            actual = set(value) if isinstance(value, dict) else set()
            raise PipelineError(
                f"{label} keys differ from the locked incident schema: "
                + ", ".join(sorted(actual ^ expected))
            )
        return value

    require_keys(
        manifest,
        {
            "schema_version",
            "incident_id",
            "recovery_kind",
            "recorded_at",
            "producer_task_id",
            "critical_sha256",
            "incident_summary",
            "evidentiary_limitations",
            "authoritative_audit",
            "incident_continuation",
            "leaked_formal_bundle",
            "governance_prestate",
            "allowed_invalid_current_report",
            "required_recovery",
            "transition_exceptions",
        },
        label="M2 accidental-prewrite incident manifest",
    )
    if (
        manifest["schema_version"] != 2
        or manifest["incident_id"] != M2_ACCIDENTAL_PREWRITE_INCIDENT_ID
        or manifest["recovery_kind"] != "m2-accidental-prewrite"
        or manifest["producer_task_id"] != "/root/m2_terminal_producer"
        or not _is_timezone_aware_iso8601(manifest["recorded_at"])
        or not isinstance(manifest["incident_summary"], str)
        or not manifest["incident_summary"].strip()
        or not isinstance(manifest["evidentiary_limitations"], list)
        or not manifest["evidentiary_limitations"]
        or not all(
            isinstance(value, str) and value.strip()
            for value in manifest["evidentiary_limitations"]
        )
    ):
        raise PipelineError("M2 accidental-prewrite incident identity is invalid")
    if enforce_current_boundary and manifest["critical_sha256"] != critical_sha256:
        raise PipelineError("M2 accidental-prewrite incident crosses critical-text state")
    transition_exceptions = manifest["transition_exceptions"]
    if not isinstance(transition_exceptions, list) or not transition_exceptions:
        raise PipelineError("M2 accidental-prewrite transition ledger is empty or malformed")
    seen_transition_keys: set[tuple[str, str, str]] = set()
    for row in transition_exceptions:
        if not isinstance(row, dict):
            raise PipelineError("M2 accidental-prewrite transition exception is malformed")
        discriminator = str(row.get("field") or row.get("action") or "")
        transition_key = (str(row.get("table", "")), str(row.get("row_id", "")), discriminator)
        if transition_key in seen_transition_keys:
            raise PipelineError("M2 accidental-prewrite transition exceptions contain a duplicate")
        seen_transition_keys.add(transition_key)
        if row.get("table") == "items" and row.get("field") == "canonical_owner_id":
            subject_changed = row.get("m2_subject_changed")
            scope_field = "m2_scope" if subject_changed is True else "m3_scope"
            expected_keys = {
                "table",
                "row_id",
                "field",
                "from",
                "to",
                scope_field,
                "m2_subject_changed",
                "reason",
            }
            expected_scope = (
                r"M2-N1-[0-9]{4}" if subject_changed is True else r"M3-N2N4-[0-9]{4}"
            )
            if (
                set(row) != expected_keys
                or not isinstance(subject_changed, bool)
                or not re.fullmatch(r"NOM-[0-9]{6}", row["row_id"])
                or not re.fullmatch(r"(?:ENT|TERM)-[0-9]{4}", row["from"])
                or row["to"] != ""
                or not re.fullmatch(expected_scope, row[scope_field])
                or not isinstance(row["reason"], str)
                or not row["reason"].strip()
            ):
                raise PipelineError(
                    "M2 accidental-prewrite item transition is malformed"
                )
            continue
        if row.get("table") == "forms" and row.get("action") == "remove-unaccepted-duplicate-surface":
            if (
                set(row)
                != {
                    "table",
                    "row_id",
                    "action",
                    "retained_row_id",
                    "item_id",
                    "zh_form",
                    "m2_scope",
                    "m2_subject_changed",
                    "reason",
                }
                or not re.fullmatch(r"FORM-[0-9]{6}", row["row_id"])
                or not re.fullmatch(r"FORM-[0-9]{6}", row["retained_row_id"])
                or row["row_id"] == row["retained_row_id"]
                or not re.fullmatch(r"NOM-[0-9]{6}", row["item_id"])
                or not isinstance(row["zh_form"], str)
                or not row["zh_form"].strip()
                or not re.fullmatch(r"M2-N1-[0-9]{4}", row["m2_scope"])
                or row["m2_subject_changed"] is not True
                or not isinstance(row["reason"], str)
                or not row["reason"].strip()
            ):
                raise PipelineError(
                    "M2 accidental-prewrite form transition is malformed"
                )
            continue
        raise PipelineError(
            "M2 accidental-prewrite transition kind is not supported"
        )

    audit = require_keys(
        manifest["authoritative_audit"],
        {"path", "sha256"},
        label="M2 accidental-prewrite authoritative audit",
    )
    expected_audit_path = (
        ROOT
        / "data"
        / "governance"
        / "incidents"
        / "M2-ACCIDENTAL-PREWRITE-20260828-audit.json"
    )
    if audit["path"] != expected_audit_path.relative_to(ROOT).as_posix():
        raise PipelineError("M2 accidental-prewrite audit path is not the locked audit")
    audit_bytes = expected_audit_path.read_bytes()
    if sha256_bytes(audit_bytes) != audit["sha256"]:
        raise PipelineError("M2 accidental-prewrite authoritative audit has drifted")
    audit_document = json.loads(audit_bytes.decode("utf-8"))
    incident_continuation = manifest["incident_continuation"]
    if (
        not isinstance(incident_continuation, dict)
        or audit_document.get("incident_continuation") != incident_continuation
    ):
        raise PipelineError(
            "M2 accidental-prewrite continuation differs from the authoritative audit"
        )
    continuation_boundary = require_keys(
        incident_continuation.get("continued_recovery_boundary"),
        {"length", "sha256"},
        label="M2 accidental-prewrite continuation boundary",
    )
    original_audit_snapshot = require_keys(
        incident_continuation.get("original_audit_snapshot"),
        {"length", "sha256"},
        label="M2 accidental-prewrite original audit snapshot",
    )
    write_scope = require_keys(
        incident_continuation.get("write_scope"),
        {"row_count", "field_scope", "checkpoint_artifacts"},
        label="M2 accidental-prewrite continuation write scope",
    )
    if (
        incident_continuation.get("affected_path") != "data/nomenclature/items.tsv"
        or incident_continuation.get("responsible_task_id")
        != "/root/m2_novel_sense_helper"
        or not _is_timezone_aware_iso8601(incident_continuation.get("recorded_at", ""))
        or write_scope["row_count"] != 52
        or write_scope["field_scope"] != "items_set values only"
        or not isinstance(write_scope["checkpoint_artifacts"], list)
        or len(write_scope["checkpoint_artifacts"]) != 3
        or "never accepted" not in incident_continuation.get("acceptance_status", "").lower()
        or not incident_continuation.get("evidentiary_limitation", "").strip()
    ):
        raise PipelineError("M2 accidental-prewrite continuation identity is invalid")
    continuation_rows = 0
    for checkpoint in write_scope["checkpoint_artifacts"]:
        checked_checkpoint = require_keys(
            checkpoint,
            {"path", "length", "sha256", "items_set_row_count"},
            label="M2 accidental-prewrite continuation checkpoint",
        )
        checkpoint_path = ROOT / checked_checkpoint["path"]
        checkpoint_bytes = checkpoint_path.read_bytes()
        if (
            checked_checkpoint["length"] != len(checkpoint_bytes)
            or checked_checkpoint["sha256"] != sha256_bytes(checkpoint_bytes)
        ):
            raise PipelineError(
                "M2 accidental-prewrite continuation checkpoint has drifted: "
                + checked_checkpoint["path"]
            )
        continuation_rows += checked_checkpoint["items_set_row_count"]
    if continuation_rows != write_scope["row_count"]:
        raise PipelineError("M2 accidental-prewrite continuation row census has drifted")

    leaked = require_keys(
        manifest["leaked_formal_bundle"],
        {"serialization", "aggregate_sha256", "files"},
        label="M2 accidental-prewrite leaked bundle",
    )
    expected_serialization = (
        "sorted path<TAB>UPPER_SHA256 joined by LF without trailing LF"
    )
    if leaked["serialization"] != expected_serialization:
        raise PipelineError("M2 accidental-prewrite bundle serialization has drifted")
    expected_paths = {
        (NOMENCLATURE_DIR / f"{table_name}.tsv").relative_to(ROOT).as_posix()
        for table_name in NOMENCLATURE_TABLE_SCHEMAS
    } | {
        N0_INVENTORY_COVERAGE_PATH.relative_to(ROOT).as_posix(),
        NOMENCLATURE_MANIFEST_PATH.relative_to(ROOT).as_posix(),
        RESEARCH_SOURCES_PATH.relative_to(ROOT).as_posix(),
    }
    file_rows = leaked["files"]
    if not isinstance(file_rows, list):
        raise PipelineError("M2 accidental-prewrite leaked file list is invalid")
    indexed_files: dict[str, dict[str, Any]] = {}
    for row in file_rows:
        checked = require_keys(
            row,
            {"path", "length", "sha256"},
            label="M2 accidental-prewrite leaked file",
        )
        path_value = checked["path"]
        if not isinstance(path_value, str) or path_value in indexed_files:
            raise PipelineError("M2 accidental-prewrite leaked file paths are invalid")
        indexed_files[path_value] = checked
    if set(indexed_files) != expected_paths:
        raise PipelineError(
            "M2 accidental-prewrite leaked file membership differs from the exact formal set"
        )
    aggregate_rows: list[str] = []
    continued_items_path = (NOMENCLATURE_DIR / "items.tsv").relative_to(
        ROOT
    ).as_posix()
    for path_value in sorted(indexed_files):
        declared = indexed_files[path_value]
        actual_path = ROOT / path_value
        actual_bytes = actual_path.read_bytes()
        actual_sha256 = sha256_bytes(actual_bytes)
        if path_value == continued_items_path:
            if (
                declared != {
                    "path": continued_items_path,
                    "length": original_audit_snapshot["length"],
                    "sha256": original_audit_snapshot["sha256"],
                }
                or continuation_boundary["length"] != len(actual_bytes)
                or continuation_boundary["sha256"] != actual_sha256
            ):
                raise PipelineError(
                    "M2 accidental-prewrite continued items.tsv boundary has drifted"
                )
        elif (
            declared["length"] != len(actual_bytes)
            or declared["sha256"] != actual_sha256
        ):
            raise PipelineError(
                f"M2 accidental-prewrite leaked formal file has drifted: {path_value}"
            )
        # The aggregate is the immutable *original* incident snapshot.  The
        # separately locked continuation boundary deliberately does not rewrite
        # that historical hash.
        aggregate_rows.append(f"{path_value}\t{declared['sha256']}")
    aggregate_sha256 = sha256_text("\n".join(aggregate_rows))
    if aggregate_sha256 != leaked["aggregate_sha256"]:
        raise PipelineError("M2 accidental-prewrite leaked formal bundle hash has drifted")

    governance = require_keys(
        manifest["governance_prestate"],
        {
            "task_receipts",
            "m2_snapshot",
            "gate",
            "reopen_adjudication_receipt_id",
            "preclosed_chains",
        },
        label="M2 accidental-prewrite governance prestate",
    )
    governance_files = {
        "task_receipts": TASK_RECEIPTS_PATH,
        "m2_snapshot": M2_NOMENCLATURE_SNAPSHOT_PATH,
        "gate": GATE_PATH,
    }
    for name, actual_path in governance_files.items():
        declared = require_keys(
            governance[name],
            {"path", "length", "sha256"},
            label=f"M2 accidental-prewrite {name}",
        )
        if not enforce_current_boundary:
            continue
        actual_bytes = actual_path.read_bytes()
        if (
            declared["path"] != actual_path.relative_to(ROOT).as_posix()
            or declared["length"] != len(actual_bytes)
            or declared["sha256"] != sha256_bytes(actual_bytes)
        ):
            raise PipelineError(
                f"M2 accidental-prewrite governance file has drifted: {name}"
            )

    allowed = require_keys(
        manifest["allowed_invalid_current_report"],
        {
            "must_be_invalid",
            "item_count",
            "chinese_projection_sha256",
            "error_count",
            "sorted_errors_sha256",
        },
        label="M2 accidental-prewrite invalid-report lock",
    )
    errors = current_report.get("errors", [])
    if not isinstance(errors, list) or not all(isinstance(value, str) for value in errors):
        raise PipelineError("M2 accidental-prewrite current report errors are malformed")
    sorted_errors_sha256 = sha256_text("\n".join(sorted(errors)))
    if enforce_current_boundary and (
        allowed["must_be_invalid"] is not True
        or current_report.get("valid") is not False
        or allowed["item_count"] != current_report.get("item_count")
        or allowed["chinese_projection_sha256"]
        != current_report.get("chinese_projection_sha256")
        or allowed["error_count"] != len(errors)
        or allowed["sorted_errors_sha256"] != sorted_errors_sha256
    ):
        raise PipelineError(
            "M2 accidental-prewrite current validation failure set differs from the incident lock"
        )

    required = require_keys(
        manifest["required_recovery"],
        {
            "n0_batch_count",
            "n1_batch_count",
            "batch_count",
            "scope_count_including_project",
            "new_receipt_count",
            "project_receipt_ids",
            "producer_artifact_aggregate_sha256",
            "producer_artifact_aggregate_serialization",
            "prior_snapshot_archive_path",
            "prior_snapshot_archive_sha256",
        },
        label="M2 accidental-prewrite recovery requirement",
    )
    topology_counts = (
        required["n0_batch_count"],
        required["n1_batch_count"],
        required["batch_count"],
        required["scope_count_including_project"],
        required["new_receipt_count"],
    )
    if not all(isinstance(value, int) and value > 0 for value in topology_counts):
        raise PipelineError("M2 accidental-prewrite recovery counts are invalid")
    expected_project_receipts = [
        f"RCP-20260828-{number:04d}"
        for number in range(
            required["batch_count"] * 3 + 1,
            required["batch_count"] * 3 + 4,
        )
    ]
    if (
        required["batch_count"]
        != required["n0_batch_count"] + required["n1_batch_count"]
        or required["scope_count_including_project"]
        != required["batch_count"] + 1
        or required["new_receipt_count"]
        != required["batch_count"] * 3 + 3
        or required["project_receipt_ids"] != expected_project_receipts
        or required["prior_snapshot_archive_sha256"]
        != governance["m2_snapshot"]["sha256"]
    ):
        raise PipelineError("M2 accidental-prewrite recovery topology has drifted")
    expected_archive_path = (
        ROOT
        / "data"
        / "editorial"
        / "history"
        / f"m2-chinese-nomenclature-snapshot-{governance['m2_snapshot']['sha256']}.json"
    )
    if (
        required["prior_snapshot_archive_path"]
        != expected_archive_path.relative_to(ROOT).as_posix()
    ):
        raise PipelineError("M2 accidental-prewrite archive target has drifted")

    if required["producer_artifact_aggregate_serialization"] != (
        "producer filename<TAB>UPPER_RAW_SHA256 in ordinal filename order, "
        "joined by LF without trailing LF"
    ):
        raise PipelineError(
            "M2 accidental-prewrite historical producer-artifact serialization has drifted"
        )
    return manifest


def _validate_m2_accidental_prewrite_continuation(
    continuation_manifest_path: Path,
    current_report: dict[str, Any],
    critical_sha256: str,
    *,
    corpus: Corpus,
    receipts: dict[str, Any],
    gate: dict[str, Any],
    decisions: dict[str, bool],
    locks: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Validate the exact post-incident M1 governance continuation.

    The predecessor remains immutable evidence of the original accident.  This
    continuation authorizes no new literary judgment: it binds the later M1
    triads and the exact machine state that an atomic M2 repair may consume.
    """

    resolved_path = continuation_manifest_path.resolve()
    if resolved_path not in {
        M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH.resolve(),
        M2_RECOVERY_ROUTE_SUCCESSOR_PATH.resolve(),
    }:
        raise PipelineError(
            "M2 accidental-prewrite continuation supports only the recorded path"
        )
    if resolved_path == M2_RECOVERY_ROUTE_SUCCESSOR_PATH.resolve():
        try:
            from scripts.m2_recovery_successor import composite_authority
        except ModuleNotFoundError:
            from m2_recovery_successor import composite_authority

        manifest = composite_authority(sys.modules[__name__], resolved_path, receipts, gate)
    else:
        manifest_bytes = resolved_path.read_bytes()
        if sha256_bytes(manifest_bytes) != M2_ACCIDENTAL_PREWRITE_CONTINUATION_SHA256:
            raise PipelineError(
                "M2 accidental-prewrite continuation manifest hash has drifted"
            )
        manifest = load_json(resolved_path)

    def require_keys(value: Any, expected: set[str], *, label: str) -> dict[str, Any]:
        if not isinstance(value, dict) or set(value) != expected:
            actual = set(value) if isinstance(value, dict) else set()
            raise PipelineError(
                f"{label} keys differ from the locked continuation schema: "
                + ", ".join(sorted(actual ^ expected))
            )
        return value

    require_keys(
        manifest,
        {
            "schema_version",
            "continuation_id",
            "recovery_kind",
            "recorded_at",
            "responsible_task_id",
            "predecessor_incident",
            "critical_transition",
            "current_governance_prestate",
            "m1_relock_authority",
            "current_invalid_report",
            "frozen_recovery_plan",
            "inherited_recovery_evidence",
        },
        label="M2 accidental-prewrite continuation manifest",
    )
    if (
        manifest["schema_version"] != 1
        or manifest["continuation_id"]
        != M2_ACCIDENTAL_PREWRITE_CONTINUATION_ID
        or manifest["recovery_kind"]
        != "m2-accidental-prewrite-governance-continuation"
        or manifest["responsible_task_id"] != "/root/m2_transition_data_migration"
        or not _is_timezone_aware_iso8601(manifest["recorded_at"])
    ):
        raise PipelineError("M2 accidental-prewrite continuation identity is invalid")

    predecessor_ref = require_keys(
        manifest["predecessor_incident"],
        {"incident_id", "path", "sha256"},
        label="M2 accidental-prewrite predecessor reference",
    )
    predecessor_relative = M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH.relative_to(
        ROOT
    ).as_posix()
    if predecessor_ref != {
        "incident_id": M2_ACCIDENTAL_PREWRITE_INCIDENT_ID,
        "path": predecessor_relative,
        "sha256": M2_ACCIDENTAL_PREWRITE_INCIDENT_SHA256,
    }:
        raise PipelineError(
            "M2 accidental-prewrite continuation predecessor identity has drifted"
        )
    predecessor = _validate_m2_accidental_prewrite_incident(
        M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH,
        current_report,
        critical_sha256,
        enforce_current_boundary=False,
    )

    critical_transition = require_keys(
        manifest["critical_transition"],
        {"from_sha256", "to_sha256", "authority_path", "authority_sha256"},
        label="M2 accidental-prewrite critical transition",
    )
    authority_path = ROOT / str(critical_transition["authority_path"])
    if (
        critical_transition["from_sha256"] != predecessor["critical_sha256"]
        or critical_transition["to_sha256"] != critical_sha256
        or critical_transition["authority_path"]
        != "data/editorial/m1-m2-cross-stage-repair.adjudication.md"
        or not authority_path.is_file()
        or sha256_bytes(authority_path.read_bytes())
        != critical_transition["authority_sha256"]
    ):
        raise PipelineError(
            "M2 accidental-prewrite continuation critical transition has drifted"
        )

    governance = require_keys(
        manifest["current_governance_prestate"],
        {"task_receipts", "m2_snapshot", "gate"},
        label="M2 accidental-prewrite continuation governance prestate",
    )
    governance_paths = {
        "task_receipts": TASK_RECEIPTS_PATH,
        "m2_snapshot": M2_NOMENCLATURE_SNAPSHOT_PATH,
        "gate": GATE_PATH,
    }
    for name, actual_path in governance_paths.items():
        declared = require_keys(
            governance[name],
            {"path", "length", "sha256"},
            label=f"M2 accidental-prewrite continuation {name}",
        )
        actual_bytes = actual_path.read_bytes()
        if declared != {
            "path": actual_path.relative_to(ROOT).as_posix(),
            "length": len(actual_bytes),
            "sha256": sha256_bytes(actual_bytes),
        }:
            raise PipelineError(
                f"M2 accidental-prewrite continuation governance file has drifted: {name}"
            )

    m1_authority = require_keys(
        manifest["m1_relock_authority"],
        {
            "decision",
            "allowed_active_lock_drift",
            "required_qa",
            "artifact_lock_transitions",
            "accepted_batch_chains",
            "stale_predecessor_receipt_ids",
        },
        label="M2 accidental-prewrite M1 relock authority",
    )
    if (
        m1_authority["decision"] != "full_text_alignment_completed"
        or m1_authority["allowed_active_lock_drift"]
        != ["full_text_alignment_completed"]
        or decisions.get("full_text_alignment_completed") is not True
        or locks["states"].get("full_text_alignment_completed") != "drifted"
    ):
        raise PipelineError(
            "M2 accidental-prewrite continuation does not bound the sole M1 lock drift"
        )

    transitions = m1_authority["artifact_lock_transitions"]
    if not isinstance(transitions, list) or len(transitions) != 5:
        raise PipelineError("M2 accidental-prewrite M1 lock transitions are malformed")
    current_gate_locks = {
        row["path"]: row["sha256"]
        for row in gate["artifact_locks"]["full_text_alignment_completed"]
    }
    expected_m1_paths = DECISION_REQUIRED_LOCK_PATHS[
        "full_text_alignment_completed"
    ]
    transition_paths: set[str] = set()
    for row in transitions:
        checked = require_keys(
            row,
            {"path", "from_sha256", "to_sha256"},
            label="M2 accidental-prewrite M1 lock transition",
        )
        path_value = checked["path"]
        if not isinstance(path_value, str) or path_value in transition_paths:
            raise PipelineError("M2 accidental-prewrite M1 lock transition is duplicated")
        transition_paths.add(path_value)
        actual_path = ROOT / path_value
        if (
            current_gate_locks.get(path_value) != checked["from_sha256"]
            or not actual_path.is_file()
            or sha256_bytes(actual_path.read_bytes()) != checked["to_sha256"]
        ):
            raise PipelineError(
                f"M2 accidental-prewrite M1 lock transition has drifted: {path_value}"
            )
    if transition_paths != expected_m1_paths:
        raise PipelineError(
            "M2 accidental-prewrite M1 lock transition membership has drifted"
        )

    chinese_alignment = validate_chinese_alignment(corpus)
    required_qa = require_keys(
        m1_authority["required_qa"],
        {
            "valid",
            "complete_for_translation",
            "scope_total",
            "final_scope_count",
            "batch_total",
            "final_batch_count",
        },
        label="M2 accidental-prewrite M1 QA requirement",
    )
    if any(
        chinese_alignment.get(field_name) != expected_value
        for field_name, expected_value in required_qa.items()
    ):
        raise PipelineError(
            "M2 accidental-prewrite continuation current M1 QA has drifted"
        )

    accepted_chains = m1_authority["accepted_batch_chains"]
    if not isinstance(accepted_chains, list) or len(accepted_chains) != 14:
        raise PipelineError(
            "M2 accidental-prewrite continuation M1 batch authority is malformed"
        )
    by_id = receipts.get("by_id", {})
    seen_scopes: set[str] = set()
    seen_receipts: set[str] = set()
    for chain in accepted_chains:
        checked = require_keys(
            chain,
            {"scope_id", "receipt_ids"},
            label="M2 accidental-prewrite continuation M1 batch chain",
        )
        scope_id = checked["scope_id"]
        receipt_ids = checked["receipt_ids"]
        if (
            not isinstance(scope_id, str)
            or scope_id in seen_scopes
            or not isinstance(receipt_ids, list)
            or len(receipt_ids) != 3
            or len(set(receipt_ids)) != 3
            or seen_receipts.intersection(receipt_ids)
        ):
            raise PipelineError(
                "M2 accidental-prewrite continuation M1 batch chain is duplicated"
            )
        seen_scopes.add(scope_id)
        seen_receipts.update(receipt_ids)
        rows = [by_id.get(receipt_id) for receipt_id in receipt_ids]
        if any(row is None for row in rows):
            raise PipelineError(
                f"M2 accidental-prewrite continuation M1 chain is missing: {scope_id}"
            )
        producer, reviewer, adjudicator = rows
        assert producer is not None and reviewer is not None and adjudicator is not None
        if (
            [row["role"] for row in rows]
            != ["producer", "counter-reviewer", "adjudicator"]
            or [row["status"] for row in rows]
            != ["completed", "completed", "accepted"]
            or any(row["stage"] != "M1" or row["scope_id"] != scope_id for row in rows)
            or reviewer["review_of_receipt_id"] != receipt_ids[0]
            or reviewer["input_sha256"] != producer["output_sha256"]
            or adjudicator["review_of_receipt_id"] != receipt_ids[1]
            or adjudicator["input_sha256"] != reviewer["output_sha256"]
            or len({row["task_id"] for row in rows}) != 3
        ):
            raise PipelineError(
                f"M2 accidental-prewrite continuation M1 chain has drifted: {scope_id}"
            )

    stale_ids = m1_authority["stale_predecessor_receipt_ids"]
    if (
        not isinstance(stale_ids, list)
        or len(stale_ids) != 42
        or len(set(stale_ids)) != 42
        or any(by_id.get(receipt_id, {}).get("status") != "stale" for receipt_id in stale_ids)
    ):
        raise PipelineError(
            "M2 accidental-prewrite continuation M1 stale lifecycle set has drifted"
        )

    invalid_report = require_keys(
        manifest["current_invalid_report"],
        {
            "must_be_invalid",
            "item_count",
            "chinese_projection_sha256",
            "error_count",
            "sorted_errors_sha256",
        },
        label="M2 accidental-prewrite continuation invalid report",
    )
    errors = current_report.get("errors", [])
    if (
        invalid_report["must_be_invalid"] is not True
        or current_report.get("valid") is not False
        or invalid_report["item_count"] != current_report.get("item_count")
        or invalid_report["chinese_projection_sha256"]
        != current_report.get("chinese_projection_sha256")
        or invalid_report["error_count"] != len(errors)
        or invalid_report["sorted_errors_sha256"]
        != sha256_text("\n".join(sorted(errors)))
    ):
        raise PipelineError(
            "M2 accidental-prewrite continuation validation failure set has drifted"
        )

    plan = require_keys(
        manifest["frozen_recovery_plan"],
        {
            "n0_batch_count",
            "n1_batch_count",
            "batch_count",
            "scope_count_including_project",
            "new_receipt_count",
            "project_receipt_ids",
        },
        label="M2 accidental-prewrite continuation frozen recovery plan",
    )
    if plan != {
        "n0_batch_count": 139,
        "n1_batch_count": 167,
        "batch_count": 306,
        "scope_count_including_project": 307,
        "new_receipt_count": 921,
        "project_receipt_ids": [
            "RCP-20260828-0910",
            "RCP-20260828-0911",
            "RCP-20260828-0912",
        ],
    }:
        raise PipelineError(
            "M2 accidental-prewrite continuation recovery topology has drifted"
        )

    inherited = require_keys(
        manifest["inherited_recovery_evidence"],
        {
            "leaked_formal_bundle_aggregate_sha256",
            "items_continuation_boundary",
            "transition_exceptions_source",
        },
        label="M2 accidental-prewrite inherited recovery evidence",
    )
    transition_source = require_keys(
        inherited["transition_exceptions_source"],
        {"path", "sha256"},
        label="M2 accidental-prewrite transition-exception source",
    )
    if (
        inherited["leaked_formal_bundle_aggregate_sha256"]
        != predecessor["leaked_formal_bundle"]["aggregate_sha256"]
        or inherited["items_continuation_boundary"]
        != predecessor["incident_continuation"]["continued_recovery_boundary"]
        or transition_source
        != {
            "path": predecessor_relative,
            "sha256": M2_ACCIDENTAL_PREWRITE_INCIDENT_SHA256,
        }
    ):
        raise PipelineError(
            "M2 accidental-prewrite continuation inherited evidence has drifted"
        )
    return predecessor, manifest


def _resolve_m2_repair_prestate(
    current_report: dict[str, Any],
    critical_sha256: str,
    *,
    corpus: Corpus | None = None,
    accidental_prewrite_recovery_manifest: Path | None = None,
) -> dict[str, Any]:
    """Resolve ordinary or exact-incident M2 repair authority."""

    receipts = validate_task_receipts()
    snapshot_document = load_json(M2_NOMENCLATURE_SNAPSHOT_PATH)
    snapshot_report = validate_m2_nomenclature_snapshot(
        current_report, critical_sha256
    )
    gate = load_json(GATE_PATH)
    decisions = validate_editorial_decisions(gate)
    locks = validate_gate_artifact_locks(gate, decisions)
    drifted_active_locks = [
        name
        for name, state in locks["states"].items()
        if decisions[name] and state != "verified"
    ]

    incident: dict[str, Any] | None = None
    continuation: dict[str, Any] | None = None
    if accidental_prewrite_recovery_manifest is None:
        if drifted_active_locks:
            raise PipelineError(
                "M2 repair refuses unrelated active gate drift: "
                + ", ".join(drifted_active_locks)
            )
        if not current_report.get("valid"):
            raise PipelineError(
                "M2 repair requires a structurally valid current nomenclature projection"
            )
    else:
        if (
            accidental_prewrite_recovery_manifest.resolve()
            not in {
                M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH.resolve(),
                M2_RECOVERY_ROUTE_SUCCESSOR_PATH.resolve(),
            }
        ):
            raise PipelineError(
                "M2 accidental-prewrite recovery requires the exact predecessor-plus-continuation authority"
            )
        unexpected_drift = sorted(
            name
            for name in drifted_active_locks
            if name != "full_text_alignment_completed"
        )
        if unexpected_drift or drifted_active_locks != [
            "full_text_alignment_completed"
        ]:
            raise PipelineError(
                "M2 accidental-prewrite continuation permits only the exact active M1 lock drift; actual: "
                + ", ".join(sorted(drifted_active_locks))
            )
        if corpus is None:
            raise PipelineError(
                "M2 accidental-prewrite continuation requires the current corpus for M1 revalidation"
            )
        incident, continuation = _validate_m2_accidental_prewrite_continuation(
            accidental_prewrite_recovery_manifest,
            current_report,
            critical_sha256,
            corpus=corpus,
            receipts=receipts,
            gate=gate,
            decisions=decisions,
            locks=locks,
        )

    repair_prestate = _m2_repair_stale_prestate(
        snapshot_document,
        snapshot_report,
        receipts,
        critical_sha256,
        allowed_prior_critical_sha256=(
            continuation["critical_transition"]["from_sha256"]
            if continuation is not None
            else None
        ),
    )
    if incident is not None:
        governance = incident["governance_prestate"]
        declared_chains = {
            scope_id: frozenset(receipt_ids)
            for scope_id, receipt_ids in governance["preclosed_chains"].items()
        }
        if (
            repair_prestate["reopen_adjudication_receipt_id"]
            != governance["reopen_adjudication_receipt_id"]
            or repair_prestate["preclosed_chains"] != declared_chains
        ):
            raise PipelineError(
                "M2 accidental-prewrite governance chain differs from the incident lock"
            )
    return {
        "receipts": receipts,
        "snapshot_document": snapshot_document,
        "snapshot_report": snapshot_report,
        "repair_prestate": repair_prestate,
        "gate": gate,
        "decisions": decisions,
        "locks": locks,
        "incident": incident,
        "continuation": continuation,
        "incident_manifest_path": (
            accidental_prewrite_recovery_manifest.resolve()
            if accidental_prewrite_recovery_manifest is not None
            else None
        ),
    }


def _prepare_m2_repair_registry(
    candidate_path: Path,
    *,
    registry_path: Path = TASK_RECEIPTS_PATH,
    preclosed_chains: dict[str, frozenset[str]] | None = None,
) -> dict[str, Any]:
    """Validate a full M2 lifecycle-and-append receipt replacement.

    A captured M2 projection can become incomplete when later Chinese-only
    full-text review finds an omitted owner or a wrong Chinese classification.
    The receipt contract permits that repair without rewriting history.  A
    still-active chain may be lifecycle-closed in the same transaction; a chain
    already closed by the linked integrity adjudication must remain byte-for-byte
    unchanged.  In both routes, a wholly new three-receipt chain replaces every
    affected scope before any formal file is touched.
    """
    official_rows = _read_exact_tsv_rows(
        registry_path, TASK_RECEIPT_HEADER, label="official receipt registry"
    )
    candidate_rows = _read_exact_tsv_rows(
        candidate_path,
        TASK_RECEIPT_HEADER,
        label="M2 repair receipt registry candidate",
        require_rows=True,
    )
    if len(candidate_rows) <= len(official_rows):
        raise PipelineError(
            "M2 repair receipt candidate must preserve every official row and "
            "append at least one new chain"
        )
    official_ids = [row["receipt_id"] for row in official_rows]
    candidate_prefix_ids = [
        row["receipt_id"] for row in candidate_rows[: len(official_rows)]
    ]
    if candidate_prefix_ids != official_ids:
        raise PipelineError(
            "M2 repair receipt candidate must preserve official row order and IDs"
        )

    lifecycle_statuses = {"stale", "superseded"}
    lifecycle_ids: set[str] = set()
    immutable_fields = tuple(
        field_name
        for field_name in TASK_RECEIPT_HEADER
        if field_name not in {"status", "notes"}
    )
    for official, candidate in zip(
        official_rows,
        candidate_rows[: len(official_rows)],
        strict=True,
    ):
        receipt_id = official["receipt_id"]
        changed_immutable = [
            field_name
            for field_name in immutable_fields
            if candidate[field_name] != official[field_name]
        ]
        if changed_immutable:
            raise PipelineError(
                f"M2 repair may not mutate receipt {receipt_id} provenance fields: "
                + ", ".join(changed_immutable)
            )
        if candidate["status"] == official["status"]:
            if candidate["notes"] != official["notes"]:
                raise PipelineError(
                    f"M2 repair may not edit notes for unchanged receipt {receipt_id}"
                )
            continue
        if official["stage"] != "M2":
            raise PipelineError(
                f"M2 repair may not change lifecycle status outside M2: {receipt_id}"
            )
        if official["status"] in lifecycle_statuses:
            raise PipelineError(
                f"M2 repair may not revive or relabel terminal lifecycle receipt {receipt_id}"
            )
        if candidate["status"] not in lifecycle_statuses:
            raise PipelineError(
                f"M2 repair lifecycle transition for {receipt_id} must end in stale or superseded"
            )
        if not candidate["notes"].strip() or candidate["notes"] == official["notes"]:
            raise PipelineError(
                f"M2 repair lifecycle transition for {receipt_id} requires a new explanatory note"
            )
        lifecycle_ids.add(receipt_id)
    if not lifecycle_ids and not preclosed_chains:
        raise PipelineError("M2 repair must lifecycle-close at least one existing M2 chain")

    candidate_text = _tsv_rows_text(TASK_RECEIPT_HEADER, candidate_rows)
    temporary_path = _temporary_receipt_registry(
        candidate_text, prefix="m2-repair-receipts-"
    )
    try:
        receipt_report = validate_task_receipts(temporary_path)
    finally:
        temporary_path.unlink(missing_ok=True)
    if not receipt_report["valid"]:
        raise PipelineError(
            "M2 repair receipt candidate failed validation: "
            + "; ".join(receipt_report["errors"][:16])
        )

    by_id = receipt_report["by_id"]
    children_by_parent: defaultdict[str, list[str]] = defaultdict(list)
    for receipt_id, row in by_id.items():
        parent_id = row["review_of_receipt_id"]
        if parent_id:
            children_by_parent[parent_id].append(receipt_id)

    def chain_ids_for(receipt_id: str) -> set[str]:
        row = by_id[receipt_id]
        if row["role"] == "producer":
            producer_id = receipt_id
            counter_ids = children_by_parent.get(producer_id, [])
            if len(counter_ids) != 1:
                raise PipelineError(
                    f"M2 lifecycle receipt {producer_id} does not resolve one counter-review"
                )
            counter_id = counter_ids[0]
        elif row["role"] == "counter-reviewer":
            producer_id = row["review_of_receipt_id"]
            counter_id = receipt_id
        else:
            counter_id = row["review_of_receipt_id"]
            counter = by_id.get(counter_id)
            if counter is None:
                raise PipelineError(
                    f"M2 lifecycle adjudication {receipt_id} has no counter-review"
                )
            producer_id = counter["review_of_receipt_id"]
        adjudication_ids = children_by_parent.get(counter_id, [])
        if len(adjudication_ids) != 1:
            raise PipelineError(
                f"M2 lifecycle counter-review {counter_id} does not resolve one adjudication"
            )
        return {producer_id, counter_id, adjudication_ids[0]}

    checked_lifecycle_chains: set[frozenset[str]] = set()
    for receipt_id in sorted(lifecycle_ids):
        chain_ids = chain_ids_for(receipt_id)
        if not chain_ids <= lifecycle_ids:
            raise PipelineError(
                "M2 repair must lifecycle-close all three rows of every invalidated chain: "
                + ", ".join(sorted(chain_ids - lifecycle_ids))
            )
        chain_statuses = {by_id[value]["status"] for value in chain_ids}
        if len(chain_statuses) != 1 or not chain_statuses <= lifecycle_statuses:
            raise PipelineError(
                "M2 repair chain lifecycle statuses must agree across producer, review, and adjudication"
            )
        checked_lifecycle_chains.add(frozenset(chain_ids))

    checked_preclosed_chains: dict[str, frozenset[str]] = {}
    for scope_id, declared_chain in (preclosed_chains or {}).items():
        chain_ids = frozenset(declared_chain)
        if len(chain_ids) != 3 or not chain_ids <= set(by_id):
            raise PipelineError(
                f"M2 repair preclosed scope {scope_id} does not identify one complete chain"
            )
        rows = [by_id[receipt_id] for receipt_id in chain_ids]
        roles = {row["role"]: row for row in rows}
        if set(roles) != {"producer", "counter-reviewer", "adjudicator"}:
            raise PipelineError(
                f"M2 repair preclosed scope {scope_id} has invalid receipt roles"
            )
        producer = roles["producer"]
        review = roles["counter-reviewer"]
        adjudication = roles["adjudicator"]
        if any(
            row["stage"] != "M2"
            or row["scope_id"] != scope_id
            or row["status"] != "stale"
            for row in rows
        ) or (
            review["review_of_receipt_id"] != producer["receipt_id"]
            or adjudication["review_of_receipt_id"] != review["receipt_id"]
        ):
            raise PipelineError(
                f"M2 repair preclosed scope {scope_id} is not one wholly stale M2 chain"
            )
        checked_preclosed_chains[scope_id] = chain_ids

    new_rows = candidate_rows[len(official_rows) :]
    new_ids = {row["receipt_id"] for row in new_rows}
    if len(new_ids) != len(new_rows):
        raise PipelineError("M2 repair appended receipt IDs must be unique")
    if any(row["stage"] != "M2" for row in new_rows):
        raise PipelineError("M2 repair may append only M2 receipt chains")
    new_adjudicators = [
        row
        for row in new_rows
        if row["role"] == "adjudicator"
    ]
    covered_new_ids: set[str] = set()
    new_scopes: set[str] = set()
    for adjudicator in new_adjudicators:
        if adjudicator["status"] != "accepted":
            raise PipelineError(
                "A final M2 repair candidate may append only accepted adjudication chains"
            )
        adjudication_id = adjudicator["receipt_id"]
        counter_id = adjudicator["review_of_receipt_id"]
        counter = by_id.get(counter_id)
        producer_id = counter["review_of_receipt_id"] if counter is not None else ""
        chain_ids = {producer_id, counter_id, adjudication_id}
        if not chain_ids <= new_ids:
            raise PipelineError(
                f"M2 repair chain ending at {adjudication_id} must be wholly appended"
            )
        producer = by_id[producer_id]
        if producer["status"] != "completed" or counter["status"] != "completed":
            raise PipelineError(
                f"M2 repair chain ending at {adjudication_id} is not completed"
            )
        covered_new_ids.update(chain_ids)
        scope_id = adjudicator["scope_id"]
        if scope_id in new_scopes:
            raise PipelineError(
                f"M2 repair appends multiple accepted chains for scope {scope_id}"
            )
        new_scopes.add(scope_id)
    if covered_new_ids != new_ids:
        raise PipelineError(
            "M2 repair receipt candidate contains appended rows outside complete accepted chains"
        )

    accepted_by_scope: defaultdict[str, list[str]] = defaultdict(list)
    for receipt_id, row in by_id.items():
        if (
            row["stage"] == "M2"
            and row["role"] == "adjudicator"
            and row["status"] == "accepted"
        ):
            accepted_by_scope[row["scope_id"]].append(receipt_id)
    duplicates = {
        scope_id: receipt_ids
        for scope_id, receipt_ids in accepted_by_scope.items()
        if len(receipt_ids) != 1
    }
    if duplicates:
        details = "; ".join(
            f"{scope_id}: {sorted(receipt_ids)}"
            for scope_id, receipt_ids in sorted(duplicates.items())
        )
        raise PipelineError(
            "M2 repair must leave exactly one active accepted adjudication per active scope: "
            + details
        )
    lifecycle_scopes = {
        by_id[next(
            receipt_id
            for receipt_id in chain
            if by_id[receipt_id]["role"] == "adjudicator"
        )]["scope_id"]
        for chain in checked_lifecycle_chains
    }
    replacement_scopes = lifecycle_scopes | set(checked_preclosed_chains)
    if not replacement_scopes <= new_scopes:
        raise PipelineError(
            "M2 repair must replace every lifecycle-closed scope with a new accepted chain: "
            + ", ".join(sorted(replacement_scopes - new_scopes))
        )
    # A repair can close historical chains and discover previously omitted N0/N1
    # scopes in the same Chinese-only transaction.  Those genuinely new scopes
    # have no lifecycle chain to replace, so do not require equality here.  The
    # assembled candidate's new scopes are still constrained to the computed
    # N0/N1 topology by ``_validate_m2_repair_scope_topology`` after its tables
    # load; candidate validation separately proves ledger completeness.
    if "PROJECT" not in replacement_scopes or "PROJECT" not in new_scopes:
        raise PipelineError(
            "M2 repair must lifecycle-close and replace the captured PROJECT chain"
        )
    return {
        "text": candidate_text,
        "rows": candidate_rows,
        "receipt_report": receipt_report,
        "lifecycle_ids": lifecycle_ids,
        "lifecycle_scopes": lifecycle_scopes,
        "preclosed_scopes": set(checked_preclosed_chains),
        "new_ids": new_ids,
        "new_scopes": new_scopes,
    }


def _m2_repair_active_staging_paths(receipt_report: dict[str, Any]) -> list[str]:
    """Return active M2 receipt outputs that are not durable formal artifacts."""
    return sorted(
        {
            row["output_path"]
            for row in receipt_report.get("by_id", {}).values()
            if row.get("stage") == "M2"
            and row.get("status") not in {"stale", "superseded"}
            and _receipt_output_path_is_staging(row.get("output_path", ""))
        }
    )


def _validate_m2_repair_item_transition(
    current_item_rows: list[dict[str, str]],
    candidate_item_rows: list[dict[str, str]],
    *,
    allowed_merge_deprecations: set[str] | None = None,
    allowed_owner_clears: set[str] | None = None,
) -> None:
    """Protect item identity and M3-only owner facts during an M2 repair."""
    def index_rows(
        rows: list[dict[str, str]], *, label: str
    ) -> tuple[dict[str, dict[str, str]], list[str]]:
        indexed: dict[str, dict[str, str]] = {}
        errors: list[str] = []
        for row_number, row in enumerate(rows, start=2):
            item_id = row.get("item_id", "")
            if not re.fullmatch(r"NOM-[0-9]{6}", item_id):
                errors.append(f"{label}:{row_number}: invalid item_id {item_id!r}")
            elif item_id in indexed:
                errors.append(f"{label}:{row_number}: duplicate item_id {item_id}")
            else:
                indexed[item_id] = row
        return indexed, errors

    current_items, current_errors = index_rows(
        current_item_rows, label="formal items.tsv"
    )
    candidate_items, candidate_errors = index_rows(
        candidate_item_rows, label="candidate items.tsv"
    )
    item_errors = [*current_errors, *candidate_errors]
    if item_errors:
        raise PipelineError(
            "M2 repair item comparison failed: " + "; ".join(item_errors[:12])
        )


    missing_existing_ids = sorted(set(current_items) - set(candidate_items))
    if missing_existing_ids:
        raise PipelineError(
            "M2 repair may not remove existing item IDs: "
            + ", ".join(missing_existing_ids[:8])
        )
    forbidden_owner_changes = sorted(
        item_id
        for item_id, current_item in current_items.items()
        if candidate_items[item_id]["canonical_owner_id"]
        != current_item["canonical_owner_id"]
        and not (
            item_id in (allowed_owner_clears or set())
            and bool(current_item["canonical_owner_id"])
            and candidate_items[item_id]["canonical_owner_id"] == ""
        )
    )
    if forbidden_owner_changes:
        raise PipelineError(
            "M2 repair may not change canonical_owner_id, which remains an M3 fact: "
            + ", ".join(forbidden_owner_changes[:8])
        )
    new_items_with_owners = sorted(
        item_id
        for item_id in set(candidate_items) - set(current_items)
        if candidate_items[item_id]["canonical_owner_id"]
    )
    if new_items_with_owners:
        raise PipelineError(
            "M2 repair new items must leave canonical_owner_id empty until M3: "
            + ", ".join(new_items_with_owners[:8])
        )
    newly_deprecated_ids = sorted(
        item_id
        for item_id, current_item in current_items.items()
        if current_item["research_status"] != "deprecated"
        and candidate_items[item_id]["research_status"] == "deprecated"
        and item_id not in (allowed_merge_deprecations or set())
    )
    if newly_deprecated_ids:
        raise PipelineError(
            "M2 omission repair may not silently deprecate existing items: "
            + ", ".join(newly_deprecated_ids[:8])
        )
    english_stage_statuses = {
        "en-researching",
        "en-reviewed",
        "rendering-review",
        "approved",
    }
    changed_historical_english_statuses = sorted(
        item_id
        for item_id, current_item in current_items.items()
        if current_item["research_status"] in english_stage_statuses
        and candidate_items[item_id]["research_status"]
        != current_item["research_status"]
        and not (
            item_id in (allowed_merge_deprecations or set())
            and candidate_items[item_id]["research_status"] == "deprecated"
        )
    )
    if changed_historical_english_statuses:
        raise PipelineError(
            "M2 repair may not alter frozen English-stage item status history: "
            + ", ".join(changed_historical_english_statuses[:8])
        )
    newly_started_english_items = sorted(
        item_id
        for item_id, candidate_item in candidate_items.items()
        if candidate_item["research_status"] in english_stage_statuses
        and (
            item_id not in current_items
            or current_items[item_id]["research_status"]
            not in english_stage_statuses
        )
    )
    if newly_started_english_items:
        raise PipelineError(
            "M2 repair may not start English-stage item work: "
            + ", ".join(newly_started_english_items[:8])
        )
    current_numeric_ids = [int(item_id.rsplit("-", 1)[1]) for item_id in current_items]
    if current_numeric_ids:
        maximum_current_id = max(current_numeric_ids)
        reused_or_inserted_ids = sorted(
            item_id
            for item_id in set(candidate_items) - set(current_items)
            if int(item_id.rsplit("-", 1)[1]) <= maximum_current_id
        )
        if reused_or_inserted_ids:
            raise PipelineError(
                "M2 repair new item IDs must append above the historical maximum: "
                + ", ".join(reused_or_inserted_ids[:8])
            )


def _classify_m2_governed_owner_clears(
    current_items: Sequence[dict[str, str]],
    candidate_items: Sequence[dict[str, str]],
    *,
    final_n1_ledger: dict[str, dict[str, Any]],
    retirement_ledger: dict[str, dict[str, Any]],
    incident_owner_clear_ids: set[str],
    owner_categories: dict[str, str],
) -> dict[str, set[str]]:
    """Prove every M3 pointer clear from locked Chinese-stage authority."""
    current = {row["item_id"]: row for row in current_items}
    candidate = {row["item_id"]: row for row in candidate_items}
    retirement_item_ids = set(retirement_ledger)
    if set(final_n1_ledger) & retirement_item_ids:
        raise PipelineError("M2 active and retirement owner-clear authorities overlap")
    if set(candidate) != set(final_n1_ledger) | retirement_item_ids:
        raise PipelineError(
            "M2 owner-clear authorities do not exactly partition candidate items: "
            f"missing={sorted(set(candidate) - set(final_n1_ledger) - retirement_item_ids)}; "
            f"extra={sorted((set(final_n1_ledger) | retirement_item_ids) - set(candidate))}"
        )
    for item_id, locked in final_n1_ledger.items():
        item = candidate[item_id]
        if item.get("research_status") == "deprecated" or any(
            item.get(field) != locked.get(field)
            for field in ("zh_form", "kind", "context_anchor")
        ):
            raise PipelineError(
                f"final N1 owner-clear authority is not exactly projected: {item_id}"
            )
    for item_id, decision in retirement_ledger.items():
        item = candidate[item_id]
        disposition = decision.get("disposition")
        target_id = decision.get("target_item_id")
        if item.get("zh_form") != decision.get("zh_form"):
            raise PipelineError(
                f"retirement owner-clear source identity drift: {item_id}"
            )
        if item.get("research_status") != "deprecated":
            raise PipelineError(f"retirement owner-clear authority remains active: {item_id}")
        if disposition in {"merge", "merge-no-independent-surface"}:
            if (
                not isinstance(target_id, str)
                or not target_id
                or target_id not in candidate
                or candidate[target_id].get("research_status") == "deprecated"
                or candidate[target_id].get("zh_form")
                != decision.get("target_zh_form")
            ):
                raise PipelineError(f"retirement merge topology drift: {item_id}")
        elif disposition == "retire-no-independent-surface":
            if target_id != "" or decision.get("target_zh_form") != "":
                raise PipelineError(f"direct retirement topology drift: {item_id}")
        else:
            raise PipelineError(f"unknown retirement disposition: {item_id}")
    actual = {
        item_id
        for item_id, row in current.items()
        if item_id in candidate
        and row.get("canonical_owner_id")
        and candidate[item_id].get("canonical_owner_id") == ""
        and row.get("canonical_owner_id") != candidate[item_id].get("canonical_owner_id")
    }
    nonclear = {
        item_id
        for item_id, row in current.items()
        if item_id in candidate
        and row.get("canonical_owner_id") != candidate[item_id].get("canonical_owner_id")
        and item_id not in actual
    }
    if nonclear:
        raise PipelineError(
            "M2 owner transition contains a change other than nonempty-to-empty: "
            + ", ".join(sorted(nonclear)[:12])
        )
    identity_changed: set[str] = set()
    incompatible: set[str] = set()
    for item_id, row in current.items():
        owner_id = row.get("canonical_owner_id", "")
        locked = final_n1_ledger.get(item_id)
        if not owner_id or locked is None:
            continue
        # Moving the Chinese evidence anchor does not change the referent.
        # Only a changed surface identity or kind can stale an M3 pointer here.
        if any(
            row[field] != locked.get(field)
            for field in ("zh_form", "kind")
        ):
            identity_changed.add(item_id)
        allowed = NOMENCLATURE_KIND_TO_OWNER_CATEGORIES.get(
            str(locked.get("kind", "")), set()
        )
        if owner_categories.get(owner_id) not in allowed:
            incompatible.add(item_id)
    categories = {
        "incident": set(incident_owner_clear_ids) & set(current),
        "producer_retirement": retirement_item_ids & set(current),
        "producer_direct_retirement": {
            item_id
            for item_id in retirement_item_ids & set(current)
            if retirement_ledger[item_id].get("disposition")
            == "retire-no-independent-surface"
        },
        "producer_no_independent_surface_merge": {
            item_id
            for item_id in retirement_item_ids & set(current)
            if retirement_ledger[item_id].get("disposition")
            == "merge-no-independent-surface"
        },
        "final_ledger_identity_changed": identity_changed,
        "final_kind_owner_category_incompatible": incompatible,
    }
    expected = set().union(*categories.values())
    unexplained = actual - expected
    missing = expected - actual
    if unexplained or missing:
        raise PipelineError(
            "M2 governed canonical-owner clear set differs from locked authority: "
            f"unexplained={sorted(unexplained)}; missing={sorted(missing)}"
        )
    return {**categories, "actual": actual}


def _m2_inherited_incident_owner_clear_transitions(
    incident: dict[str, Any] | None,
) -> dict[str, tuple[str, str]]:
    """Return only the three prewrite owner clears that remain incident authority."""
    return {
        row["row_id"]: (row["from"], row["to"])
        for row in (incident or {}).get("transition_exceptions", [])
        if row.get("table") == "items"
        and row.get("field") == "canonical_owner_id"
        and row.get("to") == ""
        and row.get("m2_subject_changed") is False
    }


def _load_m2_owner_clear_authorities(
    receipt_candidate: dict[str, Any],
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    """Load owner-clear authority only through accepted, receipt-linked N1 artifacts."""
    expected_paths = {
        "literary_ledger_path": "data/nomenclature/discovery/m2-n1-final-producer-literary-ledger.jsonl",
        "retirement_literary_ledger_path": "data/nomenclature/discovery/m2-final-producer-retirement-literary-ledger.jsonl",
    }
    morphology_relative_path = (
        "data/nomenclature/discovery/"
        "m2-repair-20260828-literary-morphology-ledger.jsonl"
    )
    morphology_path = ROOT / morphology_relative_path
    morphology_sha256: str | None = None
    try:
        recall_root_lock = _m2_recall_projection.producer_adoption_root_lock()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        raise PipelineError(
            "M2 recall producer-adoption failed trusted strict projection validation"
        ) from exc
    by_id = receipt_candidate["receipt_report"]["by_id"]
    all_producer_rows = [
        row
        for receipt_id, row in by_id.items()
        if receipt_id in receipt_candidate["new_ids"]
        and row["stage"] == "M2"
        and row["role"] == "producer"
        and (
            row["scope_id"].startswith("M2-N0-")
            or row["scope_id"].startswith("M2-N1-")
        )
        and row["status"] == "completed"
    ]
    if not all_producer_rows:
        raise PipelineError("M2 repair lacks new accepted N0/N1 producer chains")
    producer_artifacts: dict[str, dict[str, Any]] = {}
    for producer in all_producer_rows:
        if producer.get("task_id") != "/root/m2_178_200_close_read":
            raise PipelineError(
                f"M2 producer receipt task identity drift: {producer['scope_id']}"
            )
        artifact_path = (ROOT / producer["output_path"]).resolve()
        if not artifact_path.is_relative_to(ROOT.resolve()) or not artifact_path.is_file():
            raise PipelineError("M2 producer artifact path is missing or escapes the repository")
        artifact = load_json(artifact_path)
        if (
            artifact.get("producer_receipt_id") != producer["receipt_id"]
            or artifact.get("producer_task_id") != producer["task_id"]
            or artifact.get("batch_id") != producer["scope_id"]
        ):
            raise PipelineError(
                f"M2 producer artifact/receipt identity drift: {producer['scope_id']}"
            )
        producer_artifacts[producer["receipt_id"]] = artifact
        review_rows = [
            row for row in by_id.values()
            if row.get("review_of_receipt_id") == producer["receipt_id"]
        ]
        if len(review_rows) != 1:
            raise PipelineError(f"M2 producer chain is not unique: {producer['scope_id']}")
        adjudication_rows = [
            row for row in by_id.values()
            if row.get("review_of_receipt_id") == review_rows[0]["receipt_id"]
        ]
        if len(adjudication_rows) != 1:
            raise PipelineError(f"M2 review chain is not unique: {producer['scope_id']}")
        review = review_rows[0]
        adjudication = adjudication_rows[0]
        if (
            review.get("stage") != "M2"
            or review.get("scope_id") != producer["scope_id"]
            or review.get("role") != "counter-reviewer"
            or review.get("status") != "completed"
            or review.get("task_id") != "/root/m2_m1_counter_refresh"
            or adjudication.get("stage") != "M2"
            or adjudication.get("scope_id") != producer["scope_id"]
            or adjudication.get("role") != "adjudicator"
            or adjudication.get("status") != "accepted"
            or adjudication.get("task_id") != "/root"
        ):
            raise PipelineError(
                f"M2 chain role/task/status identity drift: {producer['scope_id']}"
            )
        for row, label in (
            (producer, "producer"),
            (review, "counter-review"),
            (adjudication, "adjudication"),
        ):
            chain_path = (ROOT / row["output_path"]).resolve()
            if (
                not chain_path.is_relative_to(ROOT.resolve())
                or not chain_path.is_file()
            ):
                raise PipelineError(
                    f"M2 {label} artifact path is missing or escapes the repository: "
                    f"{producer['scope_id']}"
                )
            chain_artifact = load_json(chain_path)
            lock = chain_artifact.get("recall_projection_root_lock")
            if not isinstance(lock, dict) or set(lock) != set(recall_root_lock) or lock != recall_root_lock:
                raise PipelineError(
                    f"M2 {label} artifact lacks the current exact recall projection root lock: "
                    f"{producer['scope_id']}"
                )
            if producer["scope_id"].startswith("M2-N1-"):
                if chain_artifact.get("morphology_ledger_path") != morphology_relative_path:
                    raise PipelineError(
                        f"M2 {label} artifact lacks the current exact morphology ledger lock: "
                        f"{producer['scope_id']}"
                    )
                if morphology_sha256 is None:
                    try:
                        morphology_sha256 = sha256_bytes(morphology_path.read_bytes())
                    except OSError as exc:
                        raise PipelineError(
                            "M2 morphology ledger authority is missing"
                        ) from exc
                if chain_artifact.get("morphology_ledger_sha256") != morphology_sha256:
                    raise PipelineError(
                        f"M2 {label} artifact lacks the current exact morphology ledger lock: "
                        f"{producer['scope_id']}"
                    )
            if label == "counter-review" and (
                chain_artifact.get("producer_receipt_id") != producer["receipt_id"]
                or chain_artifact.get("counter_receipt_id") != review["receipt_id"]
                or chain_artifact.get("adjudication_receipt_id")
                != adjudication["receipt_id"]
                or chain_artifact.get("counter_reviewer_task_id")
                != review["task_id"]
            ):
                raise PipelineError(
                    f"M2 counter-review artifact task/receipt identity drift: "
                    f"{producer['scope_id']}"
                )
            if label == "adjudication" and (
                chain_artifact.get("producer_receipt_id") != producer["receipt_id"]
                or chain_artifact.get("review_receipt_id") != review["receipt_id"]
                or chain_artifact.get("adjudication_receipt_id")
                != adjudication["receipt_id"]
                or chain_artifact.get("adjudicator_task_id")
                != adjudication["task_id"]
            ):
                raise PipelineError(
                    f"M2 adjudication artifact task/receipt identity drift: "
                    f"{producer['scope_id']}"
                )
    producer_rows = [
        row for row in all_producer_rows if row["scope_id"].startswith("M2-N1-")
    ]
    if not producer_rows:
        raise PipelineError("M2 owner clears lack a new accepted N1 producer chain")
    n1_producer_task_ids = {row["task_id"] for row in producer_rows}
    locked_hashes: dict[str, set[str]] = {
        "literary_ledger_sha256": set(),
        "retirement_literary_ledger_sha256": set(),
    }
    for producer in producer_rows:
        artifact = producer_artifacts[producer["receipt_id"]]
        for path_field, expected_path in expected_paths.items():
            hash_field = path_field.replace("_path", "_sha256")
            if artifact.get(path_field) != expected_path or not re.fullmatch(
                r"[0-9A-F]{64}", str(artifact.get(hash_field, ""))
            ):
                raise PipelineError(
                    f"M2 N1 producer artifact lacks exact {path_field}: {producer['scope_id']}"
                )
            locked_hashes[hash_field].add(artifact[hash_field])
    if any(len(values) != 1 for values in locked_hashes.values()):
        raise PipelineError("M2 N1 producer artifacts disagree on owner-clear ledger hashes")

    loaded: dict[str, list[dict[str, Any]]] = {}
    for path_field, relative_path in expected_paths.items():
        hash_field = path_field.replace("_path", "_sha256")
        path = ROOT / relative_path
        raw = path.read_bytes()
        digest = sha256_bytes(raw)
        if digest not in locked_hashes[hash_field]:
            raise PipelineError(f"M2 owner-clear authority hash drift: {relative_path}")
        try:
            rows = [json.loads(line) for line in raw.decode("utf-8").splitlines()]
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise PipelineError(f"M2 owner-clear authority is malformed: {relative_path}") from exc
        if not rows or any(not isinstance(row, dict) for row in rows):
            raise PipelineError(f"M2 owner-clear authority is empty or malformed: {relative_path}")
        loaded[path_field] = rows
    literary_rows = loaded["literary_ledger_path"]
    literary: dict[str, dict[str, Any]] = {}
    for row in literary_rows:
        item_id = row.get("item_id")
        if (
            not isinstance(item_id, str)
            or item_id in literary
            or row.get("producer_task_id") not in n1_producer_task_ids
            or row.get("status") != "producer-reviewed"
            or any(not isinstance(row.get(field), str) for field in ("zh_form", "kind", "context_anchor"))
        ):
            raise PipelineError("final N1 owner-clear authority identity/status drift")
        literary[item_id] = row
    retirement: dict[str, dict[str, Any]] = {}
    for row in loaded["retirement_literary_ledger_path"]:
        item_id = row.get("item_id")
        if (
            not isinstance(item_id, str)
            or item_id in retirement
            or row.get("producer_task_id") not in n1_producer_task_ids
            or row.get("status") != "producer-reviewed"
        ):
            raise PipelineError("final retirement owner-clear authority identity/status drift")
        retirement[item_id] = row
    return literary, retirement


def _validate_m2_repair_table_history(
    current_tables: dict[str, list[dict[str, str]]],
    candidate_tables: dict[str, list[dict[str, str]]],
    *,
    allowed_removed_form_ids: set[str] | None = None,
) -> None:
    """Preserve stable semantic-row IDs and lifecycle old review evidence."""

    def normalized(row: dict[str, str], header: Sequence[str]) -> dict[str, str]:
        return {field_name: row.get(field_name, "") for field_name in header}

    def indexed(
        table_name: str,
        id_field: str,
        *,
        allowed_missing_ids: set[str] | None = None,
    ) -> tuple[dict[str, dict[str, str]], dict[str, dict[str, str]]]:
        header = NOMENCLATURE_TABLE_SCHEMAS[table_name]
        current = {
            row[id_field]: normalized(row, header)
            for row in current_tables[table_name]
        }
        candidate = {
            row[id_field]: normalized(row, header)
            for row in candidate_tables[table_name]
        }
        missing = sorted(
            set(current) - set(candidate) - (allowed_missing_ids or set())
        )
        if missing:
            raise PipelineError(
                f"M2 repair may not remove historical {table_name} IDs: "
                + ", ".join(missing[:8])
            )
        return current, candidate

    def require_append_ids(
        table_name: str,
        id_field: str,
        current: dict[str, dict[str, str]],
        candidate: dict[str, dict[str, str]],
    ) -> None:
        if not current:
            return
        maximum = max(int(value.rsplit("-", 1)[1]) for value in current)
        invalid = sorted(
            value
            for value in set(candidate) - set(current)
            if int(value.rsplit("-", 1)[1]) <= maximum
        )
        if invalid:
            raise PipelineError(
                f"M2 repair new {table_name} IDs must append above the historical maximum: "
                + ", ".join(invalid[:8])
            )

    # Surface rows have no lifecycle column.  Existing relationships therefore
    # remain exact, while newly discovered bounded forms append fresh IDs.
    current_forms, candidate_forms = indexed(
        "forms",
        "form_id",
        allowed_missing_ids=allowed_removed_form_ids,
    )
    mutated_forms = sorted(
        form_id
        for form_id, row in current_forms.items()
        if form_id in candidate_forms and candidate_forms[form_id] != row
    )
    if mutated_forms:
        raise PipelineError(
            "M2 repair may not rewrite historical form rows: "
            + ", ".join(mutated_forms[:8])
        )
    require_append_ids(
        "forms", "form_id", current_forms, candidate_forms
    )

    # Prior Chinese claims remain readable.  A corrected claim is closed in
    # place only through status+notes, and its replacement uses a fresh ID.
    current_origins, candidate_origins = indexed(
        "chinese-origins", "claim_id"
    )
    origin_header = NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"]
    origin_immutable = set(origin_header) - {"status", "notes"}
    for claim_id, old in current_origins.items():
        new = candidate_origins[claim_id]
        changed = [field for field in origin_immutable if new[field] != old[field]]
        if changed:
            raise PipelineError(
                f"M2 repair may not rewrite historical origin {claim_id}: "
                + ", ".join(sorted(changed))
            )
        if new["status"] == old["status"]:
            if new["notes"] != old["notes"]:
                raise PipelineError(
                    f"M2 repair may not edit notes on unchanged origin {claim_id}"
                )
        elif (
            old["status"] == "superseded"
            or new["status"] != "superseded"
            or not new["notes"].strip()
            or new["notes"] == old["notes"]
        ):
            raise PipelineError(
                f"M2 repair origin {claim_id} permits only a documented transition to superseded"
            )
    require_append_ids(
        "chinese-origins", "claim_id", current_origins, candidate_origins
    )

    # Name decisions and per-item dossiers are review evidence.  Old rows can
    # only be lifecycle-closed; a replacement review appends a fresh row.
    for table_name, id_field in (
        ("name-analysis", "name_analysis_id"),
        ("dossiers", "dossier_id"),
    ):
        current, candidate = indexed(table_name, id_field)
        header = NOMENCLATURE_TABLE_SCHEMAS[table_name]
        immutable = set(header) - {"status", "notes"}
        for row_id, old in current.items():
            new = candidate[row_id]
            changed = [field for field in immutable if new[field] != old[field]]
            if changed:
                raise PipelineError(
                    f"M2 repair may not rewrite historical {table_name} {row_id}: "
                    + ", ".join(sorted(changed))
                )
            if new["status"] == old["status"]:
                if new["notes"] != old["notes"]:
                    raise PipelineError(
                        f"M2 repair may not edit notes on unchanged {table_name} {row_id}"
                    )
            elif (
                old["status"] == "superseded"
                or new["status"] != "superseded"
                or not new["notes"].strip()
                or new["notes"] == old["notes"]
            ):
                raise PipelineError(
                    f"M2 repair {table_name} {row_id} permits only a documented transition to superseded"
                )
            if (
                table_name == "name-analysis"
                and (
                    old["status"] == "approved"
                    or bool(old["pinyin_form"].strip())
                    or bool(old["recommended_strategy"].strip())
                )
                and new != old
            ):
                raise PipelineError(
                    f"M2 repair may not alter frozen English-stage name-analysis {row_id}"
                )
        require_append_ids(table_name, id_field, current, candidate)

    # English-stage rows remain byte-for-byte/field-for-field frozen and empty
    # throughout the Chinese-only transaction.
    for table_name in ("english-precedents", "rendering-candidates"):
        header = NOMENCLATURE_TABLE_SCHEMAS[table_name]
        current = [normalized(row, header) for row in current_tables[table_name]]
        candidate = [
            normalized(row, header) for row in candidate_tables[table_name]
        ]
        if candidate != current:
            raise PipelineError(
                f"M2 repair may not alter English-stage table {table_name}.tsv"
            )

    # Reopened M3 rows are immutable historical input.  This Chinese-only
    # transaction may append M2 rows, but it cannot revive or add M3 dossiers.
    current_dossier_ids = {
        row["dossier_id"] for row in current_tables["dossiers"]
    }
    appended_m3_dossiers = sorted(
        row["dossier_id"]
        for row in candidate_tables["dossiers"]
        if row["dossier_id"] not in current_dossier_ids and row["stage"] == "M3"
    )
    if appended_m3_dossiers:
        raise PipelineError(
            "M2 repair may not append M3 dossier history: "
            + ", ".join(appended_m3_dossiers[:8])
        )
    active_m3_dossiers = sorted(
        row["dossier_id"]
        for row in candidate_tables["dossiers"]
        if row["stage"] == "M3" and row["status"] != "superseded"
    )
    if active_m3_dossiers:
        raise PipelineError(
            "M2 repair requires M3 dossier authority to remain inactive: "
            + ", ".join(active_m3_dossiers[:8])
        )

    current_name_ids = {
        row["name_analysis_id"] for row in current_tables["name-analysis"]
    }
    new_english_name_rows = sorted(
        row["name_analysis_id"]
        for row in candidate_tables["name-analysis"]
        if row["name_analysis_id"] not in current_name_ids
        and (
            row["status"] == "approved"
            or bool(row["pinyin_form"].strip())
            or bool(row["recommended_strategy"].strip())
        )
    )
    if new_english_name_rows:
        raise PipelineError(
            "M2 repair may not append English-stage name decisions: "
            + ", ".join(new_english_name_rows[:8])
        )


def _m2_repair_explicit_merge_deprecations(
    current_tables: dict[str, list[dict[str, str]]],
    candidate_tables: dict[str, list[dict[str, str]]],
    *,
    receipt_report: dict[str, Any],
    new_receipt_ids: set[str],
    replacement_scopes: set[str],
    retirement_ledger: dict[str, dict[str, Any]] | None = None,
) -> set[str]:
    """Return deprecations proven by an exact locked retirement chain.

    Ordinary distinct-surface merges require the retired primary form on the
    locked active target.  A producer-declared no-independent-surface merge
    instead requires that form to be absent.  Same-surface merges need no
    redundant form row.  Every route still requires the same fresh superseded
    dossier, accepted target package, receipt chain, and PROJECT chain.
    """
    current_items = {row["item_id"]: row for row in current_tables["items"]}
    candidate_items = {row["item_id"]: row for row in candidate_tables["items"]}
    newly_deprecated = {
        item_id
        for item_id, old in current_items.items()
        if old["research_status"] != "deprecated"
        and candidate_items.get(item_id, {}).get("research_status") == "deprecated"
    }
    if not newly_deprecated:
        return set()
    if "PROJECT" not in replacement_scopes:
        raise PipelineError(
            "M2 item merge requires a new accepted PROJECT replacement chain"
        )

    current_forms_by_id = {
        row["form_id"]: row for row in current_tables["forms"]
    }
    current_form_ids = set(current_forms_by_id)
    current_dossier_ids = {
        row["dossier_id"] for row in current_tables["dossiers"]
    }
    appended_dossiers = [
        row
        for row in candidate_tables["dossiers"]
        if row["dossier_id"] not in current_dossier_ids
    ]
    by_receipt_id = receipt_report.get("by_id", {})
    allowed: set[str] = set()
    for retired_id in sorted(newly_deprecated):
        retired = current_items[retired_id]
        decision = (
            retirement_ledger.get(retired_id)
            if retirement_ledger is not None
            else None
        )
        if retirement_ledger is not None and decision is None:
            continue
        if decision is not None and (
            decision.get("zh_form") != retired["zh_form"]
            or candidate_items[retired_id].get("zh_form") != decision.get("zh_form")
        ):
            raise PipelineError(
                f"locked retirement source identity drift: {retired_id}"
            )
        disposition = decision.get("disposition") if decision is not None else "merge"
        if disposition == "retire-no-independent-surface":
            continue
        locked_target_id = decision.get("target_item_id") if decision is not None else None
        if disposition == "merge-no-independent-surface":
            target_id = locked_target_id
            target = candidate_items.get(str(target_id))
            if (
                not isinstance(target_id, str)
                or not target_id
                or target_id == retired_id
                or target is None
                or target.get("research_status") == "deprecated"
                or target.get("zh_form") != decision.get("target_zh_form")
                or target.get("zh_form") == retired["zh_form"]
            ):
                raise PipelineError(
                    f"no-independent-surface merge target identity drift: {retired_id}"
                )
            if any(
                row["item_id"] == target_id
                and row["zh_form"] == retired["zh_form"]
                for row in candidate_tables["forms"]
            ):
                raise PipelineError(
                    "no-independent-surface merge registered the retired source form: "
                    f"{retired_id}->{target_id}"
                )
        elif disposition == "merge" and decision is not None and (
            isinstance(locked_target_id, str)
            and locked_target_id
            and locked_target_id in candidate_items
            and candidate_items[locked_target_id]["research_status"] != "deprecated"
            and candidate_items[locked_target_id]["zh_form"] == retired["zh_form"]
            and decision.get("target_zh_form") == retired["zh_form"]
        ):
            target_id = locked_target_id
        elif disposition != "merge":
            raise PipelineError(
                f"invalid locked merge disposition: {retired_id} {disposition!r}"
            )
        else:
            target_id = ""
        takeover_forms = [
            row
            for row in candidate_tables["forms"]
            if row["zh_form"] == retired["zh_form"]
            and row["item_id"] != retired_id
            and (
                row["form_id"] not in current_form_ids
                or row == current_forms_by_id[row["form_id"]]
            )
            and row["first_source_unit"].strip()
            and row["context_anchor"].strip()
            and row["source_status"] != "source-question"
            and row["item_id"] in candidate_items
            and candidate_items[row["item_id"]]["research_status"] != "deprecated"
        ]
        if not target_id:
            if len(takeover_forms) != 1:
                continue
            target_id = takeover_forms[0]["item_id"]
            if decision is not None and (
                target_id != locked_target_id
                or candidate_items[target_id]["zh_form"]
                != decision.get("target_zh_form")
            ):
                raise PipelineError(
                    f"locked ordinary merge target/form drift: {retired_id}"
                )
        historical_m2_rows = [
            row
            for row in candidate_tables["dossiers"]
            if row["item_id"] == retired_id
            and row["stage"] == "M2"
            and row["dossier_id"] in current_dossier_ids
        ]
        if not historical_m2_rows or any(
            row["status"] != "superseded" for row in historical_m2_rows
        ):
            continue
        target_active_rows = [
            row
            for row in candidate_tables["dossiers"]
            if row["item_id"] == target_id
            and row["stage"] == "M2"
            and row["status"] == "accepted"
        ]
        merge_ledger_rows = [
            row
            for row in appended_dossiers
            if row["item_id"] == retired_id
            and row["stage"] == "M2"
            and row["status"] == "superseded"
            and row["notes"].strip()
        ]
        if len(target_active_rows) != 1 or len(merge_ledger_rows) != 1:
            continue
        target_dossier = target_active_rows[0]
        merge_ledger = merge_ledger_rows[0]
        governed_fields = (
            "research_batch_id",
            "dossier_path",
            "producer_receipt_id",
            "review_receipt_id",
            "adjudication_receipt_id",
        )
        if any(
            merge_ledger[field_name] != target_dossier[field_name]
            for field_name in governed_fields
        ):
            continue
        scope_id = merge_ledger["research_batch_id"]
        chain_ids = {
            merge_ledger["producer_receipt_id"],
            merge_ledger["review_receipt_id"],
            merge_ledger["adjudication_receipt_id"],
        }
        if (
            scope_id not in replacement_scopes
            or not chain_ids <= new_receipt_ids
            or len(chain_ids) != 3
        ):
            continue
        producer = by_receipt_id.get(merge_ledger["producer_receipt_id"])
        reviewer = by_receipt_id.get(merge_ledger["review_receipt_id"])
        adjudicator = by_receipt_id.get(merge_ledger["adjudication_receipt_id"])
        if producer is None or reviewer is None or adjudicator is None:
            continue
        if (
            producer["role"] != "producer"
            or reviewer["role"] != "counter-reviewer"
            or adjudicator["role"] != "adjudicator"
            or any(
                row["stage"] != "M2" or row["scope_id"] != scope_id
                for row in (producer, reviewer, adjudicator)
            )
            or producer["status"] != "completed"
            or reviewer["status"] != "completed"
            or adjudicator["status"] != "accepted"
            or reviewer["review_of_receipt_id"] != producer["receipt_id"]
            or adjudicator["review_of_receipt_id"] != reviewer["receipt_id"]
            or producer["output_path"] != merge_ledger["dossier_path"]
        ):
            continue
        allowed.add(retired_id)
    return allowed


def _validate_m2_repair_source_registry(
    candidate_path: Path,
    *,
    candidate_origin_path: Path | None = None,
) -> None:
    """Require an exact-prefix registry whose additions have locked M2 authority."""
    current_rows = _read_exact_tsv_rows(
        RESEARCH_SOURCES_PATH,
        RESEARCH_SOURCE_HEADER,
        label="formal research source registry",
    )
    candidate_rows = _read_exact_tsv_rows(
        candidate_path,
        RESEARCH_SOURCE_HEADER,
        label="M2 repair research source registry candidate",
    )
    if len(candidate_rows) < len(current_rows):
        raise PipelineError("M2 repair may not remove research source rows")
    if candidate_rows[: len(current_rows)] != current_rows:
        raise PipelineError(
            "M2 repair research source registry must preserve every formal row exactly and in order"
        )
    appended_rows = candidate_rows[len(current_rows) :]
    if not appended_rows:
        return
    try:
        projection = _m2_recall_projection.load_effective_projection()
    except (OSError, TypeError, ValueError) as exc:
        raise PipelineError(
            "M2 repair source additions failed trusted strict projection validation"
        ) from exc
    projected_additions = projection.get("source_additions")
    if not isinstance(projected_additions, (list, tuple)):
        raise PipelineError("M2 recall source-addition projection is malformed")
    trusted_by_id: dict[str, dict[str, str]] = {}
    expected_fields = set(RESEARCH_SOURCE_HEADER)
    for row in projected_additions:
        if (
            not isinstance(row, dict)
            or set(row) != expected_fields
            or any(not isinstance(row[field], str) for field in RESEARCH_SOURCE_HEADER)
        ):
            raise PipelineError("M2 recall source-addition projection schema drift")
        source_id = row["source_id"]
        if not source_id or source_id in trusted_by_id:
            raise PipelineError("M2 recall source-addition projection identity drift")
        trusted_by_id[source_id] = {
            field: row[field] for field in RESEARCH_SOURCE_HEADER
        }
    for row in appended_rows:
        trusted = trusted_by_id.get(row["source_id"])
        if trusted is not None and row != trusted:
            raise PipelineError(
                "M2 repair source addition differs from its trusted producer projection: "
                + row["source_id"]
            )
    origin_path = candidate_origin_path or (
        candidate_path.parent.parent / "nomenclature" / "chinese-origins.tsv"
    )
    origin_rows = _read_exact_tsv_rows(
        origin_path,
        NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"],
        label="M2 repair Chinese-origin candidate",
    )
    active_source_ids = {
        row["source_id"]
        for row in origin_rows
        if row["status"] == "supported" and row["source_id"]
    }
    locked_projection_source_ids = {
        row["source_id"]
        for row in appended_rows
        if trusted_by_id.get(row["source_id"]) == row
    }
    unused_ids = sorted(
        row["source_id"]
        for row in appended_rows
        if row["source_id"] not in active_source_ids
        and row["source_id"] not in locked_projection_source_ids
    )
    if unused_ids:
        raise PipelineError(
            "M2 repair may append only sources cited by an active supported "
            "Chinese-origin claim or exactly authorized by the trusted producer "
            "source-addition projection: "
            + ", ".join(unused_ids[:8])
        )
    english_stage_ids = sorted(
        row["source_id"]
        for row in appended_rows
        if re.fullmatch(r"en(?:-[A-Za-z0-9]+)*", row["language"])
    )
    if english_stage_ids:
        raise PipelineError(
            "M2 repair may not append English-stage research sources: "
            + ", ".join(english_stage_ids[:8])
        )


def _validate_m2_external_v2_source_registry(
    candidate_path: Path,
    *,
    candidate_origin_path: Path,
    candidate_report: dict[str, Any],
) -> None:
    """Select v2 additions only from the current validated evidence graph."""
    if not isinstance(candidate_report, dict) or candidate_report.get("valid") is not True:
        raise PipelineError("M2 v2 source additions require a valid current nomenclature report")
    screening = candidate_report.get("external_screening")
    if (not isinstance(screening, dict) or screening.get("valid") is not True
            or screening.get("complete") is not True):
        raise PipelineError("M2 v2 source additions require complete validated screening")
    groups = screening.get("groups")
    inherited_group_ids = screening.get("inherited_group_ids")
    if (not isinstance(groups, list) or not isinstance(inherited_group_ids, list)
            or any(not isinstance(gid, str) for gid in inherited_group_ids)):
        raise PipelineError("M2 v2 validated screening source links are malformed")

    current_rows = _read_exact_tsv_rows(
        RESEARCH_SOURCES_PATH, RESEARCH_SOURCE_HEADER, label="formal research source registry"
    )
    candidate_rows = _read_exact_tsv_rows(
        candidate_path, RESEARCH_SOURCE_HEADER, label="M2 v2 research source registry candidate"
    )
    if len(candidate_rows) < len(current_rows) or candidate_rows[:len(current_rows)] != current_rows:
        raise PipelineError("M2 v2 source registry must preserve every formal row exactly and in order")
    appended_rows = candidate_rows[len(current_rows):]
    if not appended_rows:
        return

    origin_rows = _read_exact_tsv_rows(
        candidate_origin_path,
        NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"],
        label="M2 v2 Chinese-origin candidate",
    )
    origins_by_id = {row["claim_id"]: row for row in origin_rows}
    if len(origins_by_id) != len(origin_rows):
        raise PipelineError("M2 v2 Chinese-origin claims contain duplicate IDs")
    selected_claim_ids = {
        claim_id for group in groups if group["mode"] in {"reuse", "new-research"}
        for claim_id in group["required_claim_ids"]
    }
    if any(claim_id not in origins_by_id or origins_by_id[claim_id]["status"] != "supported"
           or not origins_by_id[claim_id]["source_id"] for claim_id in selected_claim_ids):
        raise PipelineError("M2 v2 selected external claim lacks a supported registered source")
    selected_source_ids = {
        origins_by_id[claim_id]["source_id"] for claim_id in selected_claim_ids
    }
    for group in groups:
        if group["group_id"] not in inherited_group_ids:
            continue
        chain = group.get("inherited_chain")
        members = chain.get("members") if isinstance(chain, dict) else None
        if not isinstance(members, list) or not members:
            raise PipelineError("M2 v2 inherited source chain has no validated members")
        for member in members:
            source_ids = member.get("source_ids") if isinstance(member, dict) else None
            if not isinstance(source_ids, list) or not source_ids or any(not isinstance(value, str) for value in source_ids):
                raise PipelineError("M2 v2 inherited member source selection is malformed")
            selected_source_ids.update(source_ids)

    # validate_nomenclature has already checked metadata, language, platform and each cited chain.
    # Here every new registry row must actually be selected by those validated claims or members.
    unselected_ids = sorted({row["source_id"] for row in appended_rows} - selected_source_ids)
    if unselected_ids:
        raise PipelineError("M2 v2 may append only sources selected by validated claims or inherited members: "
                            + ", ".join(unselected_ids[:8]))


def _validate_m2_repair_scope_topology(
    new_scopes: set[str],
    *,
    corpus: Corpus,
    candidate_item_owners: dict[str, dict[str, str]],
    candidate_dossier_rows: Sequence[dict[str, str]],
) -> None:
    expected_scopes = {
        batch["batch_id"] for batch in m2_n0_inventory_batches(corpus)
    }
    expected_scopes.update(
        batch["batch_id"]
        for batch in m2_n1_research_batches(
            candidate_item_owners, candidate_dossier_rows
        )
    )
    expected_scopes.add("PROJECT")
    unexpected = sorted(new_scopes - expected_scopes)
    if unexpected:
        raise PipelineError(
            "M2 repair appends receipt scopes outside the exact candidate topology: "
            + ", ".join(unexpected[:8])
        )


def assemble_m2_repair(
    candidate_root: Path = M2_REPAIR_CANDIDATE_ROOT,
    *,
    captured_at: str | None = None,
    dry_run: bool = False,
    accepted_successor: bool = False,
    accidental_prewrite_recovery_manifest: Path | None = None,
) -> dict[str, Any]:
    """Atomically replace a stale captured M2 Chinese-only projection.

    The candidate root contains ``nomenclature/`` (all formal nomenclature
    tables, manifest, and N0 coverage), a full append-only
    ``research/sources.tsv``, plus a *complete* ``task-receipts.tsv`` registry
    candidate.  New readable receipt artifacts already live at their final
    repository paths.  Validation constructs the replacement snapshot and gate
    lock in memory, then swaps the entire formal set with rollback on any failed
    post-write check.
    """
    root = candidate_root.resolve()
    if root == NOMENCLATURE_DIR.resolve():
        raise PipelineError("M2 repair candidate must differ from the formal nomenclature root")
    candidate_nomenclature_dir = root / "nomenclature"
    candidate_manifest_path = candidate_nomenclature_dir / "manifest.json"
    candidate_coverage_path = candidate_nomenclature_dir / "n0-inventory-coverage.tsv"
    candidate_receipt_path = root / "task-receipts.tsv"
    candidate_sources_path = root / "research" / "sources.tsv"

    if _m2_external_route(load_json(candidate_manifest_path)):
        if accidental_prewrite_recovery_manifest is not None:
            raise PipelineError("M2 v2 uses its exact stage evidence, not the historical v1 recovery authority")
        return _assemble_m2_external_repair(root, captured_at=captured_at, dry_run=dry_run,
                                          accepted_successor=accepted_successor)

    if accepted_successor:
        raise PipelineError("Accepted M2 successor is limited to the current v2 external route")

    _, _, _, _, corpus, critical_sha256 = _current_corpus_for_assembly()
    current_report = validate_nomenclature(corpus, critical_sha256)
    resolved_prestate = _resolve_m2_repair_prestate(
        current_report,
        critical_sha256,
        corpus=corpus,
        accidental_prewrite_recovery_manifest=(
            accidental_prewrite_recovery_manifest
        ),
    )
    repair_prestate = resolved_prestate["repair_prestate"]
    current_gate = resolved_prestate["gate"]
    current_decisions = resolved_prestate["decisions"]
    incident = resolved_prestate["incident"]
    continuation = resolved_prestate["continuation"]
    if current_decisions["english_naming_system_approved"]:
        raise PipelineError(
            "M2 repair after accepted M3 requires a separate downstream invalidation transaction"
        )
    if current_decisions["chinese_nomenclature_research_completed"]:
        raise PipelineError(
            "M2 repair requires the explicitly reopened M2 gate to remain closed"
        )

    receipt_candidate = _prepare_m2_repair_registry(
        candidate_receipt_path,
        preclosed_chains=repair_prestate["preclosed_chains"],
    )
    receipt_report = receipt_candidate["receipt_report"]
    nonformal_active_paths = _m2_repair_active_staging_paths(receipt_report)
    if nonformal_active_paths:
        raise PipelineError(
            "M2 repair leaves active receipt artifacts in staging: "
            + ", ".join(nonformal_active_paths[:8])
        )
    _validate_m2_repair_source_registry(candidate_sources_path)
    candidate_report = validate_nomenclature(
        corpus,
        critical_sha256,
        nomenclature_dir=candidate_nomenclature_dir,
        manifest_path=candidate_manifest_path,
        research_sources_path=candidate_sources_path,
        receipt_path=candidate_receipt_path,
        coverage_path=candidate_coverage_path,
        termbase_dir=TERMBASE_DIR,
        m2_seed_path=M2_SEED_OBLIGATIONS_PATH,
        m2_snapshot_path=M2_NOMENCLATURE_SNAPSHOT_PATH,
    )
    if (
        not candidate_report.get("valid")
        or not candidate_report.get("chinese_research_complete")
        or candidate_report.get("english_naming_complete")
        or not candidate_report.get("inventory_coverage", {}).get("complete")
    ):
        raise PipelineError(
            "M2 repair candidate is not a complete Chinese-only N0-N1 projection: "
            + "; ".join(candidate_report.get("errors", [])[:16])
        )
    if (
        candidate_report.get("chinese_projection_sha256")
        == current_report.get("chinese_projection_sha256")
    ):
        raise PipelineError("M2 repair candidate does not change the Chinese projection")
    if candidate_report.get("item_count", 0) < current_report.get("item_count", 0):
        raise PipelineError("M2 omission repair may not silently reduce the item census")

    table_load_errors: list[str] = []
    current_tables = {
        table_name: _load_nomenclature_table(
            table_name, table_load_errors, nomenclature_dir=NOMENCLATURE_DIR
        )
        for table_name in NOMENCLATURE_TABLE_SCHEMAS
    }
    candidate_tables = {
        table_name: _load_nomenclature_table(
            table_name,
            table_load_errors,
            nomenclature_dir=candidate_nomenclature_dir,
        )
        for table_name in NOMENCLATURE_TABLE_SCHEMAS
    }
    if table_load_errors:
        raise PipelineError(
            "M2 repair table comparison failed: "
            + "; ".join(table_load_errors[:12])
        )
    _validate_m2_repair_table_history(
        current_tables,
        candidate_tables,
        allowed_removed_form_ids=(
            {
                row["row_id"]
                for row in incident["transition_exceptions"]
                if row.get("table") == "forms"
                and row.get("action") == "remove-unaccepted-duplicate-surface"
            }
            if incident is not None
            else None
        ),
    )
    final_n1_owner_authority, retirement_owner_authority = (
        _load_m2_owner_clear_authorities(receipt_candidate)
    )
    explicit_merge_deprecations = _m2_repair_explicit_merge_deprecations(
        current_tables,
        candidate_tables,
        receipt_report=receipt_report,
        new_receipt_ids=receipt_candidate["new_ids"],
        replacement_scopes=receipt_candidate["new_scopes"],
        retirement_ledger=retirement_owner_authority,
    )
    inherited_incident_owner_clears = (
        _m2_inherited_incident_owner_clear_transitions(incident)
    )
    incident_owner_clear_ids = set(inherited_incident_owner_clears)
    termbase_errors: list[str] = []
    owner_categories = {
        **{
            row["entity_id"]: row["category"]
            for row in _load_termbase_table(TERMBASE_DIR, "entities", termbase_errors)
        },
        **{
            row["term_id"]: row["category"]
            for row in _load_termbase_table(TERMBASE_DIR, "terms", termbase_errors)
        },
    }
    if termbase_errors:
        raise PipelineError(
            "M2 owner-clear termbase authority failed validation: "
            + "; ".join(termbase_errors[:12])
        )
    owner_clear_classification = _classify_m2_governed_owner_clears(
        current_tables["items"],
        candidate_tables["items"],
        final_n1_ledger=final_n1_owner_authority,
        retirement_ledger=retirement_owner_authority,
        incident_owner_clear_ids=incident_owner_clear_ids,
        owner_categories=owner_categories,
    )
    _validate_m2_repair_item_transition(
        current_tables["items"],
        candidate_tables["items"],
        allowed_merge_deprecations=(
            explicit_merge_deprecations
            | owner_clear_classification["producer_direct_retirement"]
        ),
        allowed_owner_clears=owner_clear_classification["actual"],
    )
    if incident is not None:
        declared_owner_clears = inherited_incident_owner_clears
        current_items_by_id = {
            row["item_id"]: row for row in current_tables["items"]
        }
        candidate_items_by_id = {
            row["item_id"]: row for row in candidate_tables["items"]
        }
        actual_incident_owner_clears = {
            item_id: (
                current_items_by_id[item_id]["canonical_owner_id"],
                candidate_items_by_id[item_id]["canonical_owner_id"],
            )
            for item_id in declared_owner_clears
        }
        if actual_incident_owner_clears != declared_owner_clears:
            raise PipelineError(
                "M2 accidental-prewrite inherited three-owner transition ledger differs from the candidate"
            )
        declared_removed_forms = {
            row["row_id"]
            for row in incident["transition_exceptions"]
            if row.get("table") == "forms"
            and row.get("action") == "remove-unaccepted-duplicate-surface"
        }
        current_form_ids = {row["form_id"] for row in current_tables["forms"]}
        candidate_form_ids = {row["form_id"] for row in candidate_tables["forms"]}
        if current_form_ids - candidate_form_ids != declared_removed_forms:
            raise PipelineError(
                "M2 accidental-prewrite removed-form transition ledger differs from the candidate"
            )
    candidate_item_owners = {
        row["item_id"]: row for row in candidate_tables["items"]
    }
    _validate_m2_repair_scope_topology(
        receipt_candidate["new_scopes"],
        corpus=corpus,
        candidate_item_owners=candidate_item_owners,
        candidate_dossier_rows=candidate_tables["dossiers"],
    )
    if incident is not None:
        expected_n0_scopes = {
            batch["batch_id"] for batch in m2_n0_inventory_batches(corpus)
        }
        expected_n1_scopes = {
            batch["batch_id"]
            for batch in m2_n1_research_batches(
                candidate_item_owners,
                candidate_tables["dossiers"],
            )
        }
        expected_recovery_scopes = expected_n0_scopes | expected_n1_scopes | {
            "PROJECT"
        }
        if (
            receipt_candidate["new_scopes"] != expected_recovery_scopes
            or len(receipt_candidate["new_ids"])
            != len(expected_recovery_scopes) * 3
        ):
            raise PipelineError(
                "M2 accidental-prewrite recovery lacks the complete current declared-batch "
                "plus PROJECT replacement topology"
            )

    project_adjudications = [
        receipt_id
        for receipt_id, row in receipt_report["by_id"].items()
        if row["stage"] == "M2"
        and row["scope_id"] == "PROJECT"
        and row["role"] == "adjudicator"
        and row["status"] == "accepted"
    ]
    if len(project_adjudications) != 1:
        raise PipelineError(
            "M2 repair requires exactly one replacement accepted PROJECT adjudication"
        )
    adjudication_id = project_adjudications[0]
    adjudication = receipt_report["by_id"][adjudication_id]
    review_id = adjudication["review_of_receipt_id"]
    review = receipt_report["by_id"][review_id]
    producer_id = review["review_of_receipt_id"]
    producer = receipt_report["by_id"][producer_id]
    if any(
        _receipt_output_path_is_staging(path)
        for path in (
            producer["output_path"],
            review["output_path"],
            adjudication["output_path"],
        )
    ):
        raise PipelineError("Replacement M2 PROJECT chain still points into staging")

    actual_captured_at = captured_at or (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )
    if not _is_timezone_aware_iso8601(actual_captured_at):
        raise PipelineError("M2 repair captured_at must be timezone-aware ISO-8601")
    snapshot_document = m2_nomenclature_snapshot_document(
        candidate_report,
        critical_sha256,
        producer_receipt_id=producer_id,
        review_receipt_id=review_id,
        adjudication_receipt_id=adjudication_id,
        dossier_path=producer["output_path"],
        captured_at=actual_captured_at,
    )
    snapshot_text = (
        json.dumps(snapshot_document, ensure_ascii=False, indent=2, sort_keys=False)
        + "\n"
    )
    staging_dir = ROOT / "build" / "staging"
    staging_dir.mkdir(parents=True, exist_ok=True)
    temporary_snapshot: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            suffix=".json",
            prefix="m2-repair-snapshot-",
            dir=staging_dir,
            delete=False,
        ) as handle:
            handle.write(snapshot_text)
            temporary_snapshot = Path(handle.name)
        snapshot_report = validate_m2_nomenclature_snapshot(
            candidate_report,
            critical_sha256,
            snapshot_path=temporary_snapshot,
            receipt_path=candidate_receipt_path,
        )
        if not snapshot_report["valid"] or not snapshot_report["complete"]:
            raise PipelineError(
                "Replacement M2 snapshot failed validation: "
                + "; ".join(snapshot_report["errors"][:16])
            )
    finally:
        if temporary_snapshot is not None:
            temporary_snapshot.unlink(missing_ok=True)

    prior_snapshot_bytes = M2_NOMENCLATURE_SNAPSHOT_PATH.read_bytes()
    prior_snapshot_sha256 = sha256_bytes(prior_snapshot_bytes)
    prior_snapshot_archive = (
        ROOT
        / "data"
        / "editorial"
        / "history"
        / f"m2-chinese-nomenclature-snapshot-{prior_snapshot_sha256}.json"
    )
    if (
        prior_snapshot_archive.exists()
        and prior_snapshot_archive.read_bytes() != prior_snapshot_bytes
    ):
        raise PipelineError("Existing historical M2 snapshot archive has drifted")
    prior_archive_relative = prior_snapshot_archive.relative_to(ROOT).as_posix()

    # A repair changes the current snapshot lock, but every older captured M2
    # snapshot remains immutable governance evidence.  Preserve prior history
    # locks and add the snapshot being archived by this transaction.
    history_locks: dict[str, dict[str, str]] = {}
    for lock in current_gate["artifact_locks"][
        "chinese_nomenclature_research_completed"
    ]:
        path_value = lock["path"]
        if path_value.startswith("data/editorial/history/m2-"):
            history_locks[path_value] = {
                "path": path_value,
                "sha256": lock["sha256"],
            }
    archived_lock = {
        "path": prior_archive_relative,
        "sha256": prior_snapshot_sha256,
    }
    existing_archived_lock = history_locks.get(prior_archive_relative)
    if existing_archived_lock is not None and existing_archived_lock != archived_lock:
        raise PipelineError("Historical M2 snapshot gate lock conflicts with its bytes")
    history_locks[prior_archive_relative] = archived_lock

    recovery_locks: list[dict[str, str]] = []
    if incident is not None:
        if continuation is None:
            raise PipelineError(
                "M2 accidental-prewrite recovery lacks the required governance continuation"
            )
        recovery_locks.extend(
            [
                {
                    "path": M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH.relative_to(
                        ROOT
                    ).as_posix(),
                    "sha256": M2_ACCIDENTAL_PREWRITE_INCIDENT_SHA256,
                },
                {
                    "path": M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH.relative_to(
                        ROOT
                    ).as_posix(),
                    "sha256": M2_ACCIDENTAL_PREWRITE_CONTINUATION_SHA256,
                },
            ]
        )

    if resolved_prestate["incident_manifest_path"] == M2_RECOVERY_ROUTE_SUCCESSOR_PATH.resolve():
        recovery_locks.append({
            "path": M2_RECOVERY_ROUTE_SUCCESSOR_PATH.relative_to(ROOT).as_posix(),
            "sha256": M2_RECOVERY_ROUTE_SUCCESSOR_SHA256,
        })

    gate_document = json.loads(json.dumps(current_gate, ensure_ascii=False))
    if continuation is not None:
        gate_document["artifact_locks"]["full_text_alignment_completed"] = [
            {
                "path": row["path"],
                "sha256": row["to_sha256"],
            }
            for row in continuation["m1_relock_authority"][
                "artifact_lock_transitions"
            ]
        ]
    gate_document["editorial_decisions"][
        "chinese_nomenclature_research_completed"
    ] = True
    gate_document["artifact_locks"][
        "chinese_nomenclature_research_completed"
    ] = [
        {
            "path": M2_NOMENCLATURE_SNAPSHOT_PATH.relative_to(ROOT).as_posix(),
            "sha256": sha256_bytes(snapshot_text.encode("utf-8")),
        },
        *recovery_locks,
        *(history_locks[path] for path in sorted(history_locks)),
    ]
    validate_editorial_decisions(gate_document)
    gate_text = (
        json.dumps(gate_document, ensure_ascii=False, indent=2, sort_keys=False)
        + "\n"
    )

    project_texts = {
        "producer": (ROOT / producer["output_path"]).read_text(encoding="utf-8"),
        "counter-reviewer": (ROOT / review["output_path"]).read_text(
            encoding="utf-8"
        ),
        "adjudicator": (ROOT / adjudication["output_path"]).read_text(
            encoding="utf-8"
        ),
    }
    adjudication_text = project_texts["adjudicator"]
    if (
        prior_snapshot_sha256 not in adjudication_text
        or prior_archive_relative not in adjudication_text
    ):
        raise PipelineError(
            "Replacement M2 PROJECT adjudication must identify the archived prior snapshot path and hash"
        )
    if incident is not None:
        incident_relative = M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH.relative_to(
            ROOT
        ).as_posix()
        continuation_relative = (
            M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH.relative_to(ROOT).as_posix()
        )
        exact_tokens = {
            M2_ACCIDENTAL_PREWRITE_INCIDENT_ID,
            incident_relative,
            M2_ACCIDENTAL_PREWRITE_INCIDENT_SHA256,
            M2_ACCIDENTAL_PREWRITE_CONTINUATION_ID,
            continuation_relative,
            M2_ACCIDENTAL_PREWRITE_CONTINUATION_SHA256,
            incident["leaked_formal_bundle"]["aggregate_sha256"],
            prior_snapshot_sha256,
            prior_archive_relative,
        }
        if resolved_prestate["incident_manifest_path"] == M2_RECOVERY_ROUTE_SUCCESSOR_PATH.resolve():
            exact_tokens.update({
                M2_RECOVERY_ROUTE_SUCCESSOR_ID,
                M2_RECOVERY_ROUTE_SUCCESSOR_PATH.relative_to(ROOT).as_posix(),
                M2_RECOVERY_ROUTE_SUCCESSOR_SHA256,
            })
        for role, text_value in project_texts.items():
            missing_exact = sorted(
                token for token in exact_tokens if token not in text_value
            )
            if missing_exact:
                raise PipelineError(
                    f"Replacement M2 PROJECT {role} omits accidental-prewrite "
                    "structural disclosure identifiers: "
                    + ", ".join(missing_exact)
                )

    payloads: dict[Path, bytes] = {
        TASK_RECEIPTS_PATH: receipt_candidate["text"].encode("utf-8"),
        NOMENCLATURE_MANIFEST_PATH: candidate_manifest_path.read_bytes(),
        N0_INVENTORY_COVERAGE_PATH: candidate_coverage_path.read_bytes(),
        RESEARCH_SOURCES_PATH: candidate_sources_path.read_bytes(),
        prior_snapshot_archive: prior_snapshot_bytes,
        M2_NOMENCLATURE_SNAPSHOT_PATH: snapshot_text.encode("utf-8"),
        GATE_PATH: gate_text.encode("utf-8"),
    }
    for table_name in NOMENCLATURE_TABLE_SCHEMAS:
        payloads[NOMENCLATURE_DIR / f"{table_name}.tsv"] = (
            candidate_nomenclature_dir / f"{table_name}.tsv"
        ).read_bytes()

    if dry_run:
        return {
            **candidate_report,
            "snapshot_complete": True,
            "lifecycle_receipt_count": len(receipt_candidate["lifecycle_ids"]),
            "replacement_scope_count": len(receipt_candidate["new_scopes"]),
            "prior_snapshot_archive": prior_archive_relative,
            "formal_write_count": len(payloads),
            "dry_run": True,
        }

    post_write: dict[str, Any] = {}

    def verify_repaired_projection() -> None:
        final_receipts = validate_task_receipts()
        final_report = validate_nomenclature(corpus, critical_sha256)
        final_snapshot = validate_m2_nomenclature_snapshot(
            final_report, critical_sha256
        )
        final_gate = load_json(GATE_PATH)
        final_decisions = validate_editorial_decisions(final_gate)
        final_locks = validate_gate_artifact_locks(final_gate, final_decisions)
        if not final_receipts["valid"]:
            raise PipelineError("Formal M2 repair receipt verification failed")
        if (
            not final_report["valid"]
            or not final_report["chinese_research_complete"]
            or final_report["chinese_projection_sha256"]
            != candidate_report["chinese_projection_sha256"]
        ):
            raise PipelineError("Formal M2 repaired projection verification failed")
        if not final_snapshot["complete"]:
            raise PipelineError("Formal replacement M2 snapshot verification failed")
        if (
            not prior_snapshot_archive.exists()
            or sha256_bytes(prior_snapshot_archive.read_bytes())
            != prior_snapshot_sha256
        ):
            raise PipelineError("Historical M2 snapshot archive verification failed")
        if (
            not final_decisions["full_text_alignment_completed"]
            or not final_locks["verified"]["full_text_alignment_completed"]
            or not final_decisions["chinese_nomenclature_research_completed"]
            or not final_locks["verified"][
                "chinese_nomenclature_research_completed"
            ]
        ):
            raise PipelineError("Formal replacement M2 gate lock verification failed")
        post_write["report"] = final_report
        post_write["snapshot"] = final_snapshot

    _atomic_replace_file_set(payloads, verify=verify_repaired_projection)
    return {
        **post_write["report"],
        "snapshot_complete": post_write["snapshot"]["complete"],
        "lifecycle_receipt_count": len(receipt_candidate["lifecycle_ids"]),
        "replacement_scope_count": len(receipt_candidate["new_scopes"]),
        "prior_snapshot_archive": prior_archive_relative,
        "formal_write_count": len(payloads),
        "dry_run": False,
    }


def assemble_m2_task_receipts(
    candidate_path: Path = M2_CONSOLIDATED_RECEIPTS_PATH,
    *,
    registry_path: Path = TASK_RECEIPTS_PATH,
) -> dict[str, Any]:
    """Merge a complete M2 candidate registry only after combined validation."""
    if candidate_path.resolve() == registry_path.resolve():
        raise PipelineError("M2 receipt candidate must differ from the official registry")
    official_report = validate_task_receipts(registry_path)
    if not official_report["valid"]:
        raise PipelineError(
            "Cannot merge into an invalid official receipt registry: "
            + "; ".join(official_report["errors"][:8])
        )
    official_rows = _read_exact_tsv_rows(
        registry_path, TASK_RECEIPT_HEADER, label="official receipt registry"
    )
    candidate_rows = _read_exact_tsv_rows(
        candidate_path,
        TASK_RECEIPT_HEADER,
        label="M2 consolidated receipt candidate",
        require_rows=True,
    )
    existing_ids = {row["receipt_id"] for row in official_rows}
    incoming_ids: set[str] = set()
    duplicate_ids: list[str] = []
    for row in candidate_rows:
        receipt_id = row["receipt_id"]
        if receipt_id in existing_ids or receipt_id in incoming_ids:
            duplicate_ids.append(receipt_id)
        incoming_ids.add(receipt_id)
        if row["stage"] != "M2":
            raise PipelineError(
                f"M2 receipt candidate contains non-M2 receipt {receipt_id}"
            )
    if duplicate_ids:
        raise PipelineError(
            "M2 receipt merge refuses duplicate or overwrite IDs: "
            + ", ".join(sorted(set(duplicate_ids)))
        )
    combined_text = _tsv_rows_text(
        TASK_RECEIPT_HEADER, [*official_rows, *candidate_rows]
    )
    staging_dir = ROOT / "build" / "staging"
    staging_dir.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            suffix=".tsv",
            prefix="m2-receipts-assembled-",
            dir=staging_dir,
            delete=False,
        ) as handle:
            handle.write(combined_text)
            temporary_path = Path(handle.name)
        combined_report = validate_task_receipts(temporary_path)
        if not combined_report["valid"]:
            raise PipelineError(
                "Combined M2 receipt candidate failed validation: "
                + "; ".join(combined_report["errors"][:12])
            )
        accepted_by_scope: defaultdict[str, list[str]] = defaultdict(list)
        for receipt_id, receipt in combined_report["by_id"].items():
            if (
                receipt["stage"] == "M2"
                and receipt["role"] == "adjudicator"
                and receipt["status"] == "accepted"
            ):
                accepted_by_scope[receipt["scope_id"]].append(receipt_id)
        duplicate_acceptances = {
            scope_id: receipt_ids
            for scope_id, receipt_ids in accepted_by_scope.items()
            if len(receipt_ids) > 1
        }
        if duplicate_acceptances:
            details = "; ".join(
                f"{scope_id}: {sorted(receipt_ids)}"
                for scope_id, receipt_ids in sorted(duplicate_acceptances.items())
            )
            raise PipelineError(
                "M2 receipt merge refuses multiple active accepted adjudications "
                f"for one scope: {details}"
            )
        incoming_accepted_batch = any(
            row["role"] == "adjudicator"
            and row["status"] == "accepted"
            and row["scope_id"].startswith(("M2-N0-", "M2-N1-"))
            for row in candidate_rows
        )
        incoming_accepted_project = any(
            row["role"] == "adjudicator"
            and row["status"] == "accepted"
            and row["scope_id"] == "PROJECT"
            for row in candidate_rows
        )
        if (
            incoming_accepted_batch
            and registry_path.resolve() == TASK_RECEIPTS_PATH.resolve()
        ):
            _preflight_m2_accepted_batch_bundle(temporary_path)
        if (
            incoming_accepted_project
            and registry_path.resolve() == TASK_RECEIPTS_PATH.resolve()
        ):
            _preflight_m2_project_receipts(temporary_path)
        atomic_write_text(registry_path, combined_text)
        return combined_report
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def _prepare_m3_receipt_merge(
    candidate_path: Path,
    *,
    registry_path: Path = TASK_RECEIPTS_PATH,
) -> tuple[str, list[dict[str, str]]]:
    """Return a validated, append-only M3 registry candidate as TSV text."""
    if candidate_path.resolve() == registry_path.resolve():
        raise PipelineError("M3 receipt candidate must differ from the official registry")
    official_report = validate_task_receipts(registry_path)
    if not official_report["valid"]:
        raise PipelineError(
            "Cannot merge into an invalid official receipt registry: "
            + "; ".join(official_report["errors"][:8])
        )
    official_rows = _read_exact_tsv_rows(
        registry_path, TASK_RECEIPT_HEADER, label="official receipt registry"
    )
    candidate_rows = _read_exact_tsv_rows(
        candidate_path,
        TASK_RECEIPT_HEADER,
        label="M3 consolidated receipt candidate",
        require_rows=True,
    )
    existing_ids = {row["receipt_id"] for row in official_rows}
    incoming_ids: set[str] = set()
    duplicate_ids: set[str] = set()
    for row in candidate_rows:
        receipt_id = row["receipt_id"]
        if receipt_id in existing_ids or receipt_id in incoming_ids:
            duplicate_ids.add(receipt_id)
        incoming_ids.add(receipt_id)
        if row["stage"] != "M3":
            raise PipelineError(
                f"M3 receipt candidate contains non-M3 receipt {receipt_id}"
            )
    if duplicate_ids:
        raise PipelineError(
            "M3 receipt merge refuses duplicate or overwrite IDs: "
            + ", ".join(sorted(duplicate_ids))
        )
    return (
        _tsv_rows_text(TASK_RECEIPT_HEADER, [*official_rows, *candidate_rows]),
        candidate_rows,
    )


def _temporary_receipt_registry(text: str, *, prefix: str) -> Path:
    staging_dir = ROOT / "build" / "staging"
    staging_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        newline="",
        suffix=".tsv",
        prefix=prefix,
        dir=staging_dir,
        delete=False,
    ) as handle:
        handle.write(text)
        return Path(handle.name)


def _prepare_m3_successor_registry(
    candidate_path: Path,
    *,
    registry_path: Path,
    snapshot: dict[str, Any],
    pilot: dict[str, Any],
    style: dict[str, Any],
    after_m2_successor: bool = False,
) -> tuple[str, list[dict[str, str]], set[str]]:
    """Preserve history while replacing only declared, accepted M3 packages.

    This is the existing receipt lifecycle contract, not literary authority.
    The caller still validates every current package and its exact payload.
    PROJECT acceptance remains downstream of the formal package transaction.
    """
    if candidate_path.resolve() == registry_path.resolve():
        raise PipelineError("M3 successor registry must differ from the official registry")
    official = _read_exact_tsv_rows(
        registry_path, TASK_RECEIPT_HEADER, label="official receipt registry"
    )
    candidate = _read_exact_tsv_rows(
        candidate_path, TASK_RECEIPT_HEADER, label="M3 successor registry", require_rows=True
    )
    prefix, incoming = candidate[:len(official)], candidate[len(official):]
    if not incoming or [r["receipt_id"] for r in prefix] != [r["receipt_id"] for r in official]:
        raise PipelineError("M3 successor must preserve official row order and append new chains")
    old_by_id = {r["receipt_id"]: r for r in official}
    new_ids = [r["receipt_id"] for r in incoming]
    if len(set(new_ids)) != len(new_ids) or set(new_ids) & set(old_by_id):
        raise PipelineError("M3 successor refuses duplicate or recycled receipt IDs")
    if any(r["stage"] != "M3" or not r["scope_id"].startswith("M3-N2N4-") for r in incoming):
        raise PipelineError("M3 successor appends only package chains; PROJECT follows assembly")
    changed_scopes = {r["scope_id"] for r in incoming}

    def accepted_chain(stage: str, scope: str) -> set[str]:
        matches = [r for r in official if r["stage"] == stage and r["scope_id"] == scope
                   and r["role"] == "adjudicator" and r["status"] == "accepted"]
        if len(matches) != 1:
            raise PipelineError(f"M3 successor requires one current accepted {stage}/{scope} chain")
        adjudicator = matches[0]
        reviewer = old_by_id.get(adjudicator["review_of_receipt_id"], {})
        producer = old_by_id.get(reviewer.get("review_of_receipt_id", ""), {})
        rows = [producer, reviewer, adjudicator]
        if ([r.get("role") for r in rows] != ["producer", "counter-reviewer", "adjudicator"]
                or [r.get("status") for r in rows] != ["completed", "completed", "accepted"]
                or any(r.get("stage") != stage or r.get("scope_id") != scope for r in rows)):
            raise PipelineError(f"M3 successor predecessor chain is incomplete: {scope}")
        return {r["receipt_id"] for r in rows}

    fields = ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")
    def already_closed(control: dict[str, Any], stage: str, scope: str) -> None:
        ids = [control.get(f) for f in fields]
        chain = [old_by_id.get(rid, {}) for rid in ids]
        if (control.get("status") != "stale" or len(set(ids)) != 3
                or [row.get("role") for row in chain] != ["producer", "counter-reviewer", "adjudicator"]
                or len({row.get("status") for row in chain}) != 1
                or any(row.get("status") not in {"stale", "superseded"}
                       or row.get("stage") != stage or row.get("scope_id") != scope for row in chain)
                or chain[1].get("review_of_receipt_id") != ids[0]
                or chain[2].get("review_of_receipt_id") != ids[1]):
            raise PipelineError("M3 post-M2 successor requires exact already-closed dependent chains")
    if after_m2_successor:
        # The caller has verified these exact bytes against the accepted M2 P.
        already_closed(snapshot, "M3", "PROJECT")
        required_closed: set[str] = set()
    else:
        if snapshot.get("status") != "captured":
            raise PipelineError("M3 successor requires the current captured predecessor snapshot")
        project_ids = accepted_chain("M3", "PROJECT")
        if {snapshot.get(f) for f in fields} != project_ids:
            raise PipelineError("M3 successor snapshot does not identify the current PROJECT chain")
        required_closed = set(project_ids)
    for scope in changed_scopes:
        required_closed.update(accepted_chain("M3", scope))
    for control, status, scope in (
        (pilot, "approved", "PROJECT-M4-PILOT"),
        (style, "frozen", "PROJECT-M4-STYLE"),
    ):
        if control.get("status") == "not-started":
            continue
        if after_m2_successor:
            already_closed(control, "M4", scope)
            continue
        if control.get("status") != status:
            raise PipelineError("M3 successor requires completed or not-started M4 controls")
        chain = accepted_chain("M4", scope)
        if {control.get(f) for f in fields} != chain:
            raise PipelineError(f"M3 successor control does not identify its current chain: {scope}")
        required_closed.update(chain)

    changed_ids: set[str] = set()
    immutable = [f for f in TASK_RECEIPT_HEADER if f not in {"status", "notes"}]
    for before, after in zip(official, prefix, strict=True):
        receipt_id = before["receipt_id"]
        if any(before[f] != after[f] for f in immutable):
            raise PipelineError(f"M3 successor may not mutate receipt provenance: {receipt_id}")
        if before == after:
            continue
        if (receipt_id not in required_closed
                or before["status"] in {"stale", "superseded"}
                or after["status"] not in {"stale", "superseded"}
                or not after["notes"].strip() or before["notes"] == after["notes"]):
            raise PipelineError(f"M3 successor permits only documented dependent-chain closure: {receipt_id}")
        changed_ids.add(receipt_id)
    if changed_ids != required_closed:
        raise PipelineError("M3 successor must close exactly the affected package, PROJECT and M4 chains")
    # validate_task_receipts in the caller checks whole-chain lifecycle agreement,
    # actual identities, timestamps, hashes and links, including historical rows.
    return _tsv_rows_text(TASK_RECEIPT_HEADER, candidate), incoming, changed_scopes


def _m3_successor_control_payloads(
    originals: dict[Path, bytes],
) -> dict[Path, bytes]:
    """Archive exact controls and invalidate dependencies in the same transaction."""
    payloads: dict[Path, bytes] = {}
    for path in (M3_NAMING_SNAPSHOT_PATH, PILOT_APPROVAL_PATH, STYLE_FREEZE_PATH):
        raw = originals[path]
        document = json.loads(raw)
        if document["status"] == "not-started":
            continue
        archive = path.parent / "history" / f"{path.stem}-{sha256_bytes(raw)}{path.suffix}"
        if archive.exists():
            if archive.read_bytes() != raw:
                raise PipelineError(f"M3 successor historical archive collision: {archive}")
        else:
            payloads[archive] = raw
        document["status"] = "stale"
        payloads[path] = (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    gate = json.loads(originals[GATE_PATH])
    for decision in ("english_naming_system_approved", "pilot_translation_approved", "style_guide_frozen"):
        gate["editorial_decisions"][decision] = False
    payloads[GATE_PATH] = (json.dumps(gate, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    return payloads


def _validate_m3_accepted_scope_uniqueness(receipts: dict[str, Any]) -> None:
    accepted_by_scope: defaultdict[str, list[str]] = defaultdict(list)
    for receipt_id, receipt in receipts["by_id"].items():
        if (
            receipt["stage"] == "M3"
            and receipt["role"] == "adjudicator"
            and receipt["status"] == "accepted"
        ):
            accepted_by_scope[receipt["scope_id"]].append(receipt_id)
    duplicates = {
        scope_id: receipt_ids
        for scope_id, receipt_ids in accepted_by_scope.items()
        if len(receipt_ids) > 1
    }
    if duplicates:
        details = "; ".join(
            f"{scope_id}: {sorted(receipt_ids)}"
            for scope_id, receipt_ids in sorted(duplicates.items())
        )
        raise PipelineError(
            "M3 receipt merge refuses multiple active accepted adjudications "
            f"for one scope: {details}"
        )


def _current_corpus_for_assembly() -> tuple[
    dict[str, Any], str, list[str], list[LineRecord], Corpus, str
]:
    config = load_config()
    _, source_text, lines, _ = read_and_validate_baseline(config)
    records, _ = apply_patches(lines, config)
    corpus = segment_corpus(records, lines, config)
    critical_text = "\r\n".join(record.text for record in records) + "\r\n"
    critical_sha256 = sha256_bytes(critical_text.encode("utf-8"))
    return config, source_text, lines, records, corpus, critical_sha256


def assemble_m3_naming_system(
    candidate_root: Path = M3_CANDIDATE_ROOT,
    *,
    candidate_receipts_path: Path | None = None,
    successor_registry_path: Path | None = None,
    registry_path: Path = TASK_RECEIPTS_PATH,
) -> dict[str, Any]:
    """Atomically promote one complete M3 package/table candidate.

    The candidate is a full-file transaction.  Its M2 Chinese projection and
    N0 census must remain byte/subject stable, every declared M3 package
    must have exactly one accepted chain, and PROJECT receipts are deliberately
    excluded until after the final formal projection exists.
    """
    root = candidate_root.resolve()
    if root in {NOMENCLATURE_DIR.resolve(), TERMBASE_DIR.resolve()}:
        raise PipelineError("M3 candidate root must differ from the formal data roots")
    candidate_nomenclature_dir = root / "nomenclature"
    candidate_termbase_dir = root / "termbase"
    candidate_sources_path = root / "research" / "sources.tsv"
    candidate_receipts = (
        candidate_receipts_path.resolve()
        if candidate_receipts_path is not None
        else root / "receipts.tsv"
    )
    candidate_manifest_path = candidate_nomenclature_dir / "manifest.json"
    candidate_coverage_path = candidate_nomenclature_dir / "n0-inventory-coverage.tsv"
    if successor_registry_path is not None and candidate_receipts_path is not None:
        raise PipelineError("Choose either initial package receipts or a full successor registry")
    successor_originals: dict[Path, bytes] = {}
    successor_inputs: dict[Path, bytes] = {}
    after_m2_successor = False
    if successor_registry_path is not None:
        formal_paths = [registry_path, RESEARCH_SOURCES_PATH, NOMENCLATURE_MANIFEST_PATH,
                        M2_NOMENCLATURE_SNAPSHOT_PATH, M3_NAMING_SNAPSHOT_PATH,
                        PILOT_APPROVAL_PATH, STYLE_FREEZE_PATH, GATE_PATH]
        formal_paths.extend(NOMENCLATURE_DIR / f"{name}.tsv" for name in NOMENCLATURE_TABLE_SCHEMAS)
        formal_paths.extend(TERMBASE_DIR / f"{name}.tsv" for name in TERMBASE_TABLE_SCHEMAS)
        successor_originals = {path: path.read_bytes() for path in formal_paths}
        candidate_paths = [successor_registry_path, candidate_manifest_path,
                           candidate_coverage_path, candidate_sources_path]
        candidate_paths.extend(candidate_nomenclature_dir / f"{name}.tsv" for name in NOMENCLATURE_TABLE_SCHEMAS)
        candidate_paths.extend(candidate_termbase_dir / f"{name}.tsv" for name in TERMBASE_TABLE_SCHEMAS)
        successor_inputs = {path: path.read_bytes() for path in candidate_paths}
        if json.loads(successor_originals[M3_NAMING_SNAPSHOT_PATH]).get("status") == "stale":
            _m3_post_m2_successor_prestate()
            after_m2_successor = True

    config, source_text, lines, records, corpus, critical_sha256 = (
        _current_corpus_for_assembly()
    )
    current_report = validate_nomenclature(
        corpus, critical_sha256, receipt_path=registry_path,
        _chinese_only=successor_registry_path is None or after_m2_successor,
    )
    if successor_registry_path is not None and not after_m2_successor:
        prior_m3 = validate_m3_naming_snapshot(
            current_report, critical_sha256, receipt_path=registry_path
        )
        if not current_report["valid"] or not prior_m3["complete"]:
            raise PipelineError("M3 successor requires the exact accepted predecessor naming projection")
    current_snapshot = validate_m2_nomenclature_snapshot(
        current_report, critical_sha256, receipt_path=registry_path
    )
    if not current_snapshot["valid"] or not current_snapshot["complete"]:
        raise PipelineError(
            "Cannot assemble M3 without a current accepted M2 snapshot: "
            + "; ".join(current_snapshot["errors"][:8])
        )
    frozen_m2 = load_json(M2_NOMENCLATURE_SNAPSHOT_PATH)
    if frozen_m2.get("schema_version") == 2:
        require_m2_external_acceptance_for_m3(M2_NOMENCLATURE_SNAPSHOT_PATH)
    frozen_projection_sha256 = frozen_m2.get("chinese_projection_sha256")
    if current_report.get("chinese_projection_sha256") != frozen_projection_sha256:
        raise PipelineError("Current M2 Chinese projection is stale before M3 assembly")
    try:
        current_coverage_bytes = N0_INVENTORY_COVERAGE_PATH.read_bytes()
        candidate_coverage_bytes = candidate_coverage_path.read_bytes()
    except FileNotFoundError as exc:
        raise PipelineError(f"M3 candidate is missing its frozen N0 census: {exc.filename}") from exc
    if candidate_coverage_bytes != current_coverage_bytes:
        raise PipelineError("M3 candidate may not alter the frozen N0 coverage ledger")

    changed_scopes: set[str] | None = None
    if successor_registry_path is None:
        combined_text, candidate_receipt_rows = _prepare_m3_receipt_merge(
            candidate_receipts, registry_path=registry_path
        )
    else:
        official_receipts = validate_task_receipts(registry_path)
        if not official_receipts["valid"]:
            raise PipelineError("M3 successor requires a valid official receipt registry")
        combined_text, candidate_receipt_rows, changed_scopes = _prepare_m3_successor_registry(
            successor_registry_path, registry_path=registry_path,
            snapshot=json.loads(successor_originals[M3_NAMING_SNAPSHOT_PATH]),
            pilot=json.loads(successor_originals[PILOT_APPROVAL_PATH]),
            style=json.loads(successor_originals[STYLE_FREEZE_PATH]),
            after_m2_successor=after_m2_successor,
        )
    if any(row["scope_id"] == "PROJECT" for row in candidate_receipt_rows):
        raise PipelineError(
            "M3 package assembly refuses PROJECT receipts; merge the PROJECT chain "
            "only after the formal M3 projection is assembled"
        )
    temporary_receipts = _temporary_receipt_registry(
        combined_text, prefix="m3-batch-receipts-"
    )
    try:
        combined_receipts = validate_task_receipts(temporary_receipts)
        if not combined_receipts["valid"]:
            raise PipelineError(
                "Combined M3 package receipts failed validation: "
                + "; ".join(combined_receipts["errors"][:12])
            )
        _validate_m3_accepted_scope_uniqueness(combined_receipts)

        table_errors: list[str] = []
        candidate_tables = {
            name: _load_nomenclature_table(
                name, table_errors, nomenclature_dir=candidate_nomenclature_dir
            )
            for name in NOMENCLATURE_TABLE_SCHEMAS
        }
        candidate_item_owners = _unique_nomenclature_ids(
            candidate_tables["items"],
            table_name="items",
            id_field="item_id",
            pattern=r"NOM-[0-9]{6}",
            errors=table_errors,
        )
        if table_errors:
            raise PipelineError(
                "M3 candidate nomenclature tables are malformed: "
                + "; ".join(table_errors[:12])
            )
        expected_batch_ids = {
            batch["batch_id"]
            for batch in m3_n2n4_batches(
                candidate_item_owners, candidate_tables["dossiers"]
            )
        }
        accepted_batch_ids = {
            receipt["scope_id"]
            for receipt in combined_receipts["by_id"].values()
            if receipt["stage"] == "M3"
            and receipt["role"] == "adjudicator"
            and receipt["status"] == "accepted"
            and receipt["scope_id"].startswith("M3-N2N4-")
        }
        if accepted_batch_ids != expected_batch_ids:
            missing = sorted(expected_batch_ids - accepted_batch_ids)
            unexpected = sorted(accepted_batch_ids - expected_batch_ids)
            raise PipelineError(
                "M3 receipts must cover the complete declared package set "
                f"({len(accepted_batch_ids)}/{len(expected_batch_ids)}; "
                f"missing={missing[:4]}, unexpected={unexpected[:4]})"
            )
        incoming_receipt_ids = {
            row["receipt_id"] for row in candidate_receipt_rows
        }
        exact_batch_chain_ids: set[str] = set()
        for batch_id in sorted(expected_batch_ids):
            adjudication_ids = [
                receipt_id
                for receipt_id, receipt in combined_receipts["by_id"].items()
                if receipt["stage"] == "M3"
                and receipt["scope_id"] == batch_id
                and receipt["role"] == "adjudicator"
                and receipt["status"] == "accepted"
            ]
            if len(adjudication_ids) != 1:
                raise PipelineError(
                    f"{batch_id}: expected exactly one accepted M3 adjudication"
                )
            adjudication_id = adjudication_ids[0]
            adjudication = combined_receipts["by_id"][adjudication_id]
            review_id = adjudication["review_of_receipt_id"]
            review = combined_receipts["by_id"].get(review_id, {})
            producer_id = review.get("review_of_receipt_id", "")
            if changed_scopes is None or batch_id in changed_scopes:
                exact_batch_chain_ids.update({producer_id, review_id, adjudication_id})
            else:
                # Unchanged packages retain the exact existing accepted chain.
                for receipt_id in (producer_id, review_id, adjudication_id):
                    old = official_receipts["by_id"].get(receipt_id, {})
                    new = combined_receipts["by_id"][receipt_id]
                    if any(old.get(f) != new.get(f) for f in TASK_RECEIPT_HEADER):
                        raise PipelineError(f"M3 successor changed an inherited package chain: {batch_id}")
        if incoming_receipt_ids != exact_batch_chain_ids:
            raise PipelineError(
                "M3 package receipt candidate must contain exactly the three-row "
                "chain for every new or replaced package"
            )

        termbase_report = validate_termbase(
            config,
            corpus,
            source_text,
            lines,
            records,
            termbase_dir=candidate_termbase_dir,
        )
        if not termbase_report["valid"]:
            raise PipelineError(
                "M3 candidate termbase failed validation: "
                + "; ".join(termbase_report["errors"][:12])
            )
        candidate_report = validate_nomenclature(
            corpus,
            critical_sha256,
            nomenclature_dir=candidate_nomenclature_dir,
            manifest_path=candidate_manifest_path,
            research_sources_path=candidate_sources_path,
            receipt_path=temporary_receipts,
            coverage_path=candidate_coverage_path,
            termbase_dir=candidate_termbase_dir,
            m2_seed_path=M2_SEED_OBLIGATIONS_PATH,
            m2_snapshot_path=M2_NOMENCLATURE_SNAPSHOT_PATH,
        )
        if (
            not candidate_report["valid"]
            or not candidate_report["english_naming_complete"]
            or not candidate_report["canonical_promotion_complete"]
            or candidate_report["accepted_m3_batches"]
            != candidate_report["m3_batch_total"]
        ):
            raise PipelineError(
                "M3 candidate failed complete N2-N4 validation: "
                + "; ".join(candidate_report["errors"][:16]),
                report=candidate_report,
            )
        if candidate_report.get("chinese_projection_sha256") != frozen_projection_sha256:
            raise PipelineError(
                "M3 candidate changes the accepted frozen M2 Chinese projection"
            )

        payloads: dict[Path, bytes] = {
            registry_path: combined_text.encode("utf-8"),
            NOMENCLATURE_MANIFEST_PATH: candidate_manifest_path.read_bytes(),
            RESEARCH_SOURCES_PATH: candidate_sources_path.read_bytes(),
        }
        for table_name in NOMENCLATURE_TABLE_SCHEMAS:
            payloads[NOMENCLATURE_DIR / f"{table_name}.tsv"] = (
                candidate_nomenclature_dir / f"{table_name}.tsv"
            ).read_bytes()
        for table_name in TERMBASE_TABLE_SCHEMAS:
            payloads[TERMBASE_DIR / f"{table_name}.tsv"] = (
                candidate_termbase_dir / f"{table_name}.tsv"
            ).read_bytes()
        if successor_registry_path is not None:
            if not after_m2_successor:
                payloads.update(_m3_successor_control_payloads(successor_originals))
            for path, expected in {**successor_originals, **successor_inputs}.items():
                if path.read_bytes() != expected:
                    raise PipelineError(f"M3 successor input changed during preflight: {path}")
        post_write: dict[str, Any] = {}

        def verify_formal_projection() -> None:
            final_report = validate_nomenclature(
                corpus, critical_sha256, receipt_path=registry_path
            )
            final_termbase = validate_termbase(
                config, corpus, source_text, lines, records
            )
            if (
                not final_report["valid"]
                or not final_report["english_naming_complete"]
                or not final_termbase["valid"]
                or final_report.get("chinese_projection_sha256")
                != frozen_projection_sha256
            ):
                raise PipelineError("Formal M3 post-write verification failed")
            post_write["report"] = final_report

        _atomic_replace_file_set(payloads, verify=verify_formal_projection)
        final_report = post_write["report"]
        return {
            **final_report,
            "termbase_valid": True,
            "formal_write_count": len(payloads),
        }
    finally:
        temporary_receipts.unlink(missing_ok=True)


def _preflight_m3_project_receipts(receipt_path: Path) -> None:
    """Bind the final M3 PROJECT chain to the current naming projection."""
    _, _, _, _, corpus, critical_sha256 = _current_corpus_for_assembly()
    report = validate_nomenclature(corpus, critical_sha256, receipt_path=receipt_path)
    m2_snapshot = validate_m2_nomenclature_snapshot(
        report, critical_sha256, receipt_path=receipt_path
    )
    if (
        not report.get("valid")
        or not report.get("english_naming_complete")
        or not report.get("canonical_promotion_complete")
        or report.get("accepted_m3_batches") != report.get("m3_batch_total")
        or not m2_snapshot.get("complete")
    ):
        raise PipelineError(
            "M3 PROJECT receipts require the complete formal N2-N4 projection "
            "and a current accepted M2 snapshot"
        )
    receipts = validate_task_receipts(receipt_path)
    by_id = receipts["by_id"]
    adjudication_ids = [
        receipt_id
        for receipt_id, receipt in by_id.items()
        if receipt["stage"] == "M3"
        and receipt["scope_id"] == "PROJECT"
        and receipt["role"] == "adjudicator"
        and receipt["status"] == "accepted"
    ]
    if len(adjudication_ids) != 1:
        raise PipelineError(
            "M3 PROJECT receipt preflight requires exactly one accepted "
            f"adjudication, found {len(adjudication_ids)}"
        )
    adjudication_id = adjudication_ids[0]
    adjudication = by_id[adjudication_id]
    review_id = adjudication["review_of_receipt_id"]
    review = by_id.get(review_id)
    producer_id = review["review_of_receipt_id"] if review is not None else ""
    producer = by_id.get(producer_id)
    if review is None or producer is None:
        raise PipelineError("M3 PROJECT adjudication does not resolve a complete chain")
    if any(
        _receipt_output_path_is_staging(path)
        for path in (
            producer["output_path"],
            review["output_path"],
            adjudication["output_path"],
        )
    ):
        raise PipelineError("M3 PROJECT chain still points into staging")
    subject_sha256 = m3_naming_snapshot_subject_sha256(
        report, critical_sha256
    )
    errors = validate_receipt_chain(
        receipts,
        producer_receipt_id=producer_id,
        review_receipt_id=review_id,
        adjudication_receipt_id=adjudication_id,
        stage="M3",
        scope_id="PROJECT",
        dossier_path=producer["output_path"],
        subject_sha256=subject_sha256,
    )
    if errors:
        raise PipelineError(
            "M3 PROJECT receipt preflight failed: " + "; ".join(errors[:12])
        )


def assemble_m3_task_receipts(
    candidate_path: Path = M3_CONSOLIDATED_RECEIPTS_PATH,
    *,
    registry_path: Path = TASK_RECEIPTS_PATH,
) -> dict[str, Any]:
    """Atomically append an exact M3 PROJECT receipt chain.

    Accepted batch receipts belong to :func:`assemble_m3_naming_system`, where
    receipts and their governed tables are one transaction.
    """
    combined_text, candidate_rows = _prepare_m3_receipt_merge(
        candidate_path, registry_path=registry_path
    )
    if any(row["scope_id"].startswith("M3-N2N4-") for row in candidate_rows):
        raise PipelineError(
            "M3 package receipts must be merged atomically with m3-assemble"
        )
    if any(row["scope_id"] != "PROJECT" for row in candidate_rows):
        raise PipelineError(
            "m3-receipts-assemble accepts only the final M3 PROJECT chain"
        )
    temporary_path = _temporary_receipt_registry(
        combined_text, prefix="m3-project-receipts-"
    )
    try:
        combined_report = validate_task_receipts(temporary_path)
        if not combined_report["valid"]:
            raise PipelineError(
                "Combined M3 receipt candidate failed validation: "
                + "; ".join(combined_report["errors"][:12])
            )
        _validate_m3_accepted_scope_uniqueness(combined_report)
        incoming_ids = {row["receipt_id"] for row in candidate_rows}
        incoming_acceptances = [
            row["receipt_id"]
            for row in candidate_rows
            if row["role"] == "adjudicator" and row["status"] == "accepted"
        ]
        if len(incoming_acceptances) != 1:
            raise PipelineError(
                "M3 PROJECT receipt candidate requires exactly one accepted adjudication"
            )
        adjudication = combined_report["by_id"][incoming_acceptances[0]]
        review_id = adjudication["review_of_receipt_id"]
        review = combined_report["by_id"].get(review_id, {})
        producer_id = review.get("review_of_receipt_id", "")
        exact_chain_ids = {producer_id, review_id, incoming_acceptances[0]}
        if incoming_ids != exact_chain_ids:
            raise PipelineError(
                "M3 PROJECT receipt candidate must contain exactly its three-row chain"
            )
        _preflight_m3_project_receipts(temporary_path)
        atomic_write_text(registry_path, combined_text)
        return combined_report
    finally:
        temporary_path.unlink(missing_ok=True)


def _m4_entry_is_authorized(
    nomenclature_report: dict[str, Any],
    critical_sha256: str,
    *,
    receipt_path: Path | None = None,
) -> bool:
    """Return whether the accepted, locked M3 projection permits M4 work."""
    m3_snapshot = validate_m3_naming_snapshot(
        nomenclature_report,
        critical_sha256,
        receipt_path=receipt_path,
    )
    gate_document = load_json(GATE_PATH)
    decisions = validate_editorial_decisions(gate_document)
    locks = validate_gate_artifact_locks(gate_document, decisions)
    return bool(
        nomenclature_report.get("valid")
        and nomenclature_report.get("english_naming_complete")
        and nomenclature_report.get("canonical_promotion_complete")
        and m3_snapshot.get("complete")
        and decisions.get("english_naming_system_approved")
        and locks.get("verified", {}).get("english_naming_system_approved")
    )


def _prepare_task_receipt_merge(
    candidate_path: Path,
    *,
    registry_path: Path = TASK_RECEIPTS_PATH,
) -> tuple[str, list[dict[str, str]], str]:
    """Return an append-only receipt candidate combined with the registry."""
    if candidate_path.resolve() == registry_path.resolve():
        raise PipelineError("Receipt candidate must differ from the official registry")
    try:
        official_registry_sha256 = sha256_bytes(registry_path.read_bytes())
    except OSError as exc:
        raise PipelineError(
            f"Cannot read official receipt registry before preflight: {registry_path}"
        ) from exc
    official_report = validate_task_receipts(registry_path)
    if not official_report["valid"]:
        raise PipelineError(
            "Cannot merge into an invalid official receipt registry: "
            + "; ".join(official_report["errors"][:8])
        )
    official_rows = _read_exact_tsv_rows(
        registry_path, TASK_RECEIPT_HEADER, label="official receipt registry"
    )
    candidate_rows = _read_exact_tsv_rows(
        candidate_path,
        TASK_RECEIPT_HEADER,
        label="consolidated receipt candidate",
        require_rows=True,
    )
    existing_ids = {row["receipt_id"] for row in official_rows}
    incoming_ids: set[str] = set()
    duplicate_ids: set[str] = set()
    for row in candidate_rows:
        receipt_id = row["receipt_id"]
        if receipt_id in existing_ids or receipt_id in incoming_ids:
            duplicate_ids.add(receipt_id)
        incoming_ids.add(receipt_id)
    if duplicate_ids:
        raise PipelineError(
            "M4 receipt merge refuses duplicate or overwrite IDs: "
            + ", ".join(sorted(duplicate_ids))
        )
    return (
        _tsv_rows_text(TASK_RECEIPT_HEADER, [*official_rows, *candidate_rows]),
        candidate_rows,
        official_registry_sha256,
    )


def assemble_task_receipts(
    candidate_path: Path,
    *,
    registry_path: Path = TASK_RECEIPTS_PATH,
) -> dict[str, Any]:
    """Validate and atomically append receipt history from any milestone."""
    combined_text, _candidate_rows, official_registry_sha256 = (
        _prepare_task_receipt_merge(candidate_path, registry_path=registry_path)
    )
    temporary_path = _temporary_receipt_registry(
        combined_text, prefix="receipts-assembled-"
    )
    try:
        combined_report = validate_task_receipts(temporary_path)
        if not combined_report["valid"]:
            raise PipelineError(
                "Combined receipt candidate failed validation: "
                + "; ".join(combined_report["errors"][:12])
            )
        try:
            current_registry_sha256 = sha256_bytes(registry_path.read_bytes())
        except OSError as exc:
            raise PipelineError(
                "Official receipt registry changed or became unreadable during preflight"
            ) from exc
        if current_registry_sha256 != official_registry_sha256:
            raise PipelineError(
                "Official receipt registry changed during preflight; aborting to "
                "avoid losing a concurrent append"
            )
        atomic_write_text(registry_path, combined_text)
        return combined_report
    finally:
        temporary_path.unlink(missing_ok=True)


def _m4_control_receipt_ids(
    pilot_document: dict[str, Any], style_document: dict[str, Any]
) -> set[str]:
    """Return the receipt references selected by the current M4 controls.

    The pilot collection and the style freeze are the two literary artifacts.
    Samples are source-bound members of the locked pilot collection, not
    independent governance artifacts. Historical sample chains may remain in
    the registry, but current control references cannot be reused.
    """
    fields = (
        "producer_receipt_id",
        "review_receipt_id",
        "adjudication_receipt_id",
    )
    controls = (
        ("pilot approval collection", pilot_document),
        ("style freeze control", style_document),
    )

    values: list[str] = []
    for label, control in controls:
        chain_values = [control.get(field_name) for field_name in fields]
        if not all(
            isinstance(value, str)
            and re.fullmatch(r"RCP-[0-9]{8}-[0-9]{4}", value)
            for value in chain_values
        ):
            raise PipelineError(
                f"M4 receipt preflight requires a complete receipt chain for {label}"
            )
        normalized_values = [
            value for value in chain_values if isinstance(value, str)
        ]
        if len(set(normalized_values)) != len(fields):
            raise PipelineError(
                f"M4 receipt preflight requires three distinct receipt references for {label}"
            )
        values.extend(normalized_values)

    if len(values) != len(set(values)):
        raise PipelineError(
            "M4 current controls must not reuse receipt references across artifacts"
        )
    return set(values)


def assemble_m4_task_receipts(
    candidate_path: Path = M4_CONSOLIDATED_RECEIPTS_PATH,
    *,
    registry_path: Path = TASK_RECEIPTS_PATH,
) -> dict[str, Any]:
    """Atomically append M4 history after validating the current controls.

    A candidate may include rework, superseded, or other historical M4 rows.
    Acceptance is determined solely by the chains referenced by the current
    pilot and style controls.
    """
    combined_text, _candidate_rows, official_registry_sha256 = _prepare_task_receipt_merge(
        candidate_path, registry_path=registry_path
    )
    temporary_path = _temporary_receipt_registry(
        combined_text, prefix="m4-receipts-assembled-"
    )
    try:
        combined_report = validate_task_receipts(temporary_path)
        if not combined_report["valid"]:
            raise PipelineError(
                "Combined M4 receipt candidate failed validation: "
                + "; ".join(combined_report["errors"][:12])
            )
        pilot_document = load_json(PILOT_APPROVAL_PATH)
        style_document = load_json(STYLE_FREEZE_PATH)
        current_ids = _m4_control_receipt_ids(pilot_document, style_document)
        missing_current_ids = current_ids - set(combined_report["by_id"])
        if missing_current_ids:
            raise PipelineError(
                "Combined M4 receipt registry is missing current control references: "
                + ", ".join(sorted(missing_current_ids))
            )

        _, _, _, _, corpus, critical_sha256 = _current_corpus_for_assembly()
        nomenclature_report = validate_nomenclature(
            corpus, critical_sha256, receipt_path=temporary_path
        )
        if not _m4_entry_is_authorized(
            nomenclature_report,
            critical_sha256,
            receipt_path=temporary_path,
        ):
            raise PipelineError("M4 receipt assembly requires the accepted locked M3 gate")
        pilot_report = validate_pilot_approval(
            corpus,
            critical_sha256,
            entry_authorized=True,
            receipt_path=temporary_path,
        )
        style_report = validate_style_freeze(
            entry_authorized=True,
            pilot_report=pilot_report,
            receipt_path=temporary_path,
        )
        if not pilot_report["complete"] or not style_report["complete"]:
            raise PipelineError(
                "M4 controls failed final receipt preflight: "
                + "; ".join(
                    [*pilot_report["errors"], *style_report["errors"]][:16]
                )
            )
        try:
            current_registry_sha256 = sha256_bytes(registry_path.read_bytes())
        except OSError as exc:
            raise PipelineError(
                "Official receipt registry changed or became unreadable during M4 preflight"
            ) from exc
        if current_registry_sha256 != official_registry_sha256:
            raise PipelineError(
                "Official receipt registry changed during M4 preflight; aborting to "
                "avoid losing a concurrent append"
            )
        atomic_write_text(registry_path, combined_text)
        return combined_report
    finally:
        temporary_path.unlink(missing_ok=True)


def assemble_m2_n1_ledgers(
    corpus: Corpus,
    critical_sha256: str,
    *,
    nomenclature_dir: Path = NOMENCLATURE_DIR,
    manifest_path: Path | None = None,
    research_sources_path: Path = RESEARCH_SOURCES_PATH,
    receipt_path: Path = TASK_RECEIPTS_PATH,
    coverage_path: Path | None = None,
) -> dict[str, Any]:
    """Promote a complete set of exact accepted N1 batch chains transactionally."""
    effective_manifest_path = manifest_path or (nomenclature_dir / "manifest.json")
    if _m2_external_route(load_json(effective_manifest_path)):
        return assemble_m2_external_ledgers(corpus, critical_sha256, nomenclature_dir=nomenclature_dir,
            manifest_path=effective_manifest_path, research_sources_path=research_sources_path,
            receipt_path=receipt_path, coverage_path=coverage_path)
    effective_coverage_path = coverage_path or (
        nomenclature_dir / "n0-inventory-coverage.tsv"
    )
    load_errors: list[str] = []
    tables = {
        name: _load_nomenclature_table(
            name, load_errors, nomenclature_dir=nomenclature_dir
        )
        for name in NOMENCLATURE_TABLE_SCHEMAS
    }
    if load_errors:
        raise PipelineError("Cannot assemble M2 N1 ledgers: " + "; ".join(load_errors[:12]))
    manifest = load_json(effective_manifest_path)
    expected_manifest_keys = {
        "schema_version",
        "source_layer",
        "source_critical_sha256",
        "inventory_frozen",
        "chinese_research_complete",
        "english_naming_complete",
        "external_novel_translations",
        "notes",
    }
    if set(manifest) != expected_manifest_keys:
        raise PipelineError("Cannot assemble M2 N1: nomenclature manifest keys drifted")
    if manifest.get("english_naming_complete") is not False:
        raise PipelineError("Cannot assemble M2 N1 after English naming completion")
    if manifest.get("external_novel_translations") != "excluded":
        raise PipelineError("Cannot assemble M2 N1 while external novel translations are in scope")
    if tables["english-precedents"] or tables["rendering-candidates"]:
        raise PipelineError("Cannot assemble M2 N1 after English naming work has started")

    receipts = validate_task_receipts(receipt_path)
    if not receipts["valid"]:
        raise PipelineError(
            "Cannot assemble M2 N1 from an invalid receipt registry: "
            + "; ".join(receipts["errors"][:8])
        )
    item_errors: list[str] = []
    item_owners = _unique_nomenclature_ids(
        tables["items"],
        table_name="items",
        id_field="item_id",
        pattern=r"NOM-[0-9]{6}",
        errors=item_errors,
    )
    if item_errors or not item_owners:
        raise PipelineError(
            "Cannot assemble M2 N1 without a valid non-empty item census: "
            + "; ".join(item_errors[:8])
        )
    n0_report = validate_n0_inventory_coverage(
        corpus,
        item_owners,
        coverage_path=effective_coverage_path,
        receipt_path=receipt_path,
    )
    if not n0_report["valid"] or not n0_report["complete"]:
        raise PipelineError(
            "Cannot assemble M2 N1 before exact N0 completion: "
            + "; ".join(n0_report["errors"][:8])
        )

    active_items = {
        item_id: row
        for item_id, row in item_owners.items()
        if row["research_status"] != "deprecated"
    }
    for item_id, row in active_items.items():
        if row["research_status"] not in {"identified", "zh-researching", "zh-reviewed"}:
            raise PipelineError(
                f"Cannot assemble M2 N1: {item_id} has later-stage status {row['research_status']!r}"
            )

    names_by_item: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
    for row in tables["name-analysis"]:
        names_by_item[row["item_id"]].append(row)
        if row["pinyin_form"].strip() or row["recommended_strategy"].strip():
            raise PipelineError("Cannot assemble M2 N1 after English name design has started")
        if row["status"] not in {"proposed", "reviewed"}:
            raise PipelineError(
                f"Cannot assemble M2 N1: {row['name_analysis_id']} is not at a Chinese-stage status"
            )
    for item_id, item in active_items.items():
        if item["kind"] in NOMENCLATURE_NAME_KINDS and len(names_by_item[item_id]) != 1:
            raise PipelineError(
                f"Cannot assemble M2 N1: {item_id} requires exactly one name-analysis row"
            )

    dossiers_by_item: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
    for row in tables["dossiers"]:
        if row["stage"] == "M3" and row["status"] != "superseded":
            raise PipelineError("Cannot assemble M2 N1 after active M3 dossier work has started")
        if row["stage"] == "M2" and row["status"] != "superseded":
            dossiers_by_item[row["item_id"]].append(row)
    for item_id in active_items:
        if len(dossiers_by_item[item_id]) != 1:
            raise PipelineError(
                f"Cannot assemble M2 N1: {item_id} requires exactly one active producer dossier row"
            )

    by_id = receipts["by_id"]
    batch_chains: dict[str, dict[str, str]] = {}
    batch_errors: list[str] = []
    for batch in m2_n1_research_batches(item_owners, tables["dossiers"]):
        batch_id = batch["batch_id"]
        adjudication_ids = [
            receipt_id
            for receipt_id, receipt in by_id.items()
            if receipt["role"] == "adjudicator"
            and receipt["stage"] == "M2"
            and receipt["scope_id"] == batch_id
            and receipt["status"] == "accepted"
        ]
        if len(adjudication_ids) != 1:
            batch_errors.append(
                f"{batch_id}: expected exactly one accepted adjudication, found {len(adjudication_ids)}"
            )
            continue
        adjudication_id = adjudication_ids[0]
        adjudication = by_id[adjudication_id]
        review_id = adjudication["review_of_receipt_id"]
        review = by_id.get(review_id)
        producer_id = review["review_of_receipt_id"] if review is not None else ""
        producer = by_id.get(producer_id)
        if review is None or producer is None:
            batch_errors.append(f"{batch_id}: accepted adjudication does not resolve a full chain")
            continue
        chain_paths = (producer["output_path"], review["output_path"], adjudication["output_path"])
        if any(_receipt_output_path_is_staging(path) for path in chain_paths):
            batch_errors.append(f"{batch_id}: formal N1 chain still points into staging")
            continue
        dossier_path = producer["output_path"]
        item_ids = list(batch["item_ids"])
        subject_sha256 = m2_n1_batch_subject_sha256(
            item_ids, item_owners=item_owners, tables=tables
        )
        errors = validate_receipt_chain(
            receipts,
            producer_receipt_id=producer_id,
            review_receipt_id=review_id,
            adjudication_receipt_id=adjudication_id,
            stage="M2",
            scope_id=batch_id,
            dossier_path=dossier_path,
            subject_sha256=subject_sha256,
        )
        artifact_report = {"errors": []}
        if not errors:
            artifact_report = validate_m2_n1_batch_artifacts(
                batch=batch,
                item_owners=item_owners,
                tables=tables,
                receipts=receipts,
                producer_receipt_id=producer_id,
                review_receipt_id=review_id,
                adjudication_receipt_id=adjudication_id,
                dossier_path=dossier_path,
                subject_sha256=subject_sha256,
            )
            errors.extend(artifact_report["errors"])
        if errors:
            batch_errors.extend(f"{batch_id}: {message}" for message in errors)
            continue
        for item_id in item_ids:
            dossier = dossiers_by_item[item_id][0]
            if dossier["research_batch_id"] != batch_id:
                batch_errors.append(f"{batch_id}/{item_id}: dossier package membership drifted")
            if dossier["producer_receipt_id"] != producer_id:
                batch_errors.append(f"{batch_id}/{item_id}: producer receipt differs from the exact chain")
            if dossier["dossier_path"] != dossier_path:
                batch_errors.append(f"{batch_id}/{item_id}: producer dossier path differs from the exact chain")
            if dossier["review_receipt_id"] not in {"", review_id}:
                batch_errors.append(f"{batch_id}/{item_id}: review receipt would be overwritten")
            if dossier["adjudication_receipt_id"] not in {"", adjudication_id}:
                batch_errors.append(f"{batch_id}/{item_id}: adjudication receipt would be overwritten")
            if dossier["status"] not in {"unresolved", "accepted"}:
                batch_errors.append(f"{batch_id}/{item_id}: dossier is not promotable")
        batch_chains[batch_id] = {
            "producer_receipt_id": producer_id,
            "review_receipt_id": review_id,
            "adjudication_receipt_id": adjudication_id,
            "dossier_path": dossier_path,
        }
    expected_batches = m2_n1_research_batches(item_owners, tables["dossiers"])
    if batch_errors or len(batch_chains) != len(expected_batches):
        raise PipelineError(
            "M2 N1 assembly failed before formal ledger write: "
            + "; ".join(batch_errors[:16])
        )

    for item_id, item in active_items.items():
        item["research_status"] = "zh-reviewed"
        batch_id = next(
            batch["batch_id"]
            for batch in expected_batches
            if item_id in batch["item_ids"]
        )
        chain = batch_chains[batch_id]
        dossier = dossiers_by_item[item_id][0]
        dossier.update(
            {
                "research_batch_id": batch_id,
                "dossier_path": chain["dossier_path"],
                "producer_receipt_id": chain["producer_receipt_id"],
                "review_receipt_id": chain["review_receipt_id"],
                "adjudication_receipt_id": chain["adjudication_receipt_id"],
                "status": "accepted",
            }
        )
        if item["kind"] in NOMENCLATURE_NAME_KINDS:
            names_by_item[item_id][0].update(
                {
                    "status": "reviewed",
                    "review_receipt_id": chain["review_receipt_id"],
                }
            )
    manifest.update(
        {
            "source_critical_sha256": critical_sha256,
            "inventory_frozen": True,
            "chinese_research_complete": True,
            "english_naming_complete": False,
            "external_novel_translations": "excluded",
            "notes": (
                "M2 N0 full-corpus inventory and N1 Chinese-internal provenance "
                "research are accepted through declared literary packages with Codex "
                "producer, independent "
                "counter-review, and adjudication chains. N2-N4 English naming "
                "research remains not started; external novel translations remain "
                "excluded."
            ),
        }
    )

    staging_parent = ROOT / "build" / "staging"
    staging_parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="m2-n1-candidate-", dir=staging_parent) as name:
        candidate_dir = Path(name)
        for table_name, rows in tables.items():
            atomic_write_text(
                candidate_dir / f"{table_name}.tsv",
                _tsv_rows_text(NOMENCLATURE_TABLE_SCHEMAS[table_name], rows),
            )
        candidate_manifest_path = candidate_dir / "manifest.json"
        write_json(candidate_manifest_path, manifest)
        report = validate_nomenclature(
            corpus,
            critical_sha256,
            nomenclature_dir=candidate_dir,
            manifest_path=candidate_manifest_path,
            research_sources_path=research_sources_path,
            receipt_path=receipt_path,
            coverage_path=effective_coverage_path,
        )
        if (
            not report["valid"]
            or not report["chinese_research_complete"]
            or report["english_naming_complete"]
            or report["english_work_started"]
        ):
            raise PipelineError(
                "Assembled M2 N1 candidate failed final validation: "
                + "; ".join(report["errors"][:16])
            )
        payloads = {
            nomenclature_dir / "items.tsv": (
                candidate_dir / "items.tsv"
            ).read_bytes(),
            nomenclature_dir / "name-analysis.tsv": (
                candidate_dir / "name-analysis.tsv"
            ).read_bytes(),
            nomenclature_dir / "dossiers.tsv": (
                candidate_dir / "dossiers.tsv"
            ).read_bytes(),
            effective_manifest_path: candidate_manifest_path.read_bytes(),
        }
        _atomic_replace_file_set(payloads)
    report["assembled_batch_count"] = len(batch_chains)
    return report


def m2_nomenclature_snapshot_document(
    nomenclature_report: dict[str, Any],
    critical_sha256: str,
    *,
    producer_receipt_id: str | None = None,
    review_receipt_id: str | None = None,
    adjudication_receipt_id: str | None = None,
    dossier_path: str | None = None,
    captured_at: str | None = None,
) -> dict[str, Any]:
    """Build the exact snapshot payload; governance metadata is subject-excluded."""
    external_route = nomenclature_report.get("acceptance_profile") == M2_EXTERNAL_PROFILE
    return {
        "schema_version": 2 if external_route else 1,
        **({"acceptance_profile": M2_EXTERNAL_PROFILE,
            "input_count": nomenclature_report["external_screening"]["input_total"],
            "tp_count": M2_EXTERNAL_TP_COUNT,
            "screening_sha256": nomenclature_report["external_screening"]["screening_sha256"],
            "prior_snapshot": nomenclature_report["external_screening"]["prior_snapshot"]} if external_route else {}),
        "status": "captured",
        "source_critical_sha256": critical_sha256,
        "chinese_projection_sha256": nomenclature_report.get(
            "chinese_projection_sha256"
        ),
        "scope_count": 0 if external_route else int(
            nomenclature_report.get("inventory_coverage", {}).get("scope_total", 0)
        ),
        "item_count": nomenclature_report.get("item_count"),
        "producer_receipt_id": producer_receipt_id,
        "review_receipt_id": review_receipt_id,
        "adjudication_receipt_id": adjudication_receipt_id,
        "dossier_path": dossier_path,
        "captured_at": captured_at,
        "notes": (
            "Captured from the complete v2 Chinese external-input screening and required N1 evidence, "
            "with independent PROJECT production, counter-review and adjudication. Completed TP is inherited "
            "with its limits; historical N0 obligations are not declared complete. English-stage choices remain excluded."
            if external_route else M2_NOMENCLATURE_SNAPSHOT_NOTES
        ),
    }


def m2_nomenclature_snapshot_subject_sha256(
    nomenclature_report: dict[str, Any], critical_sha256: str
) -> str:
    """Expose the subject a PROJECT producer dossier must lock before capture."""
    return governed_subject_sha256(
        m2_nomenclature_snapshot_document(nomenclature_report, critical_sha256)
    )


def capture_m2_nomenclature_snapshot(
    nomenclature_report: dict[str, Any],
    critical_sha256: str,
    *,
    output_path: Path = M2_NOMENCLATURE_SNAPSHOT_PATH,
    receipt_path: Path = TASK_RECEIPTS_PATH,
    captured_at: str | None = None,
) -> dict[str, Any]:
    """Capture an already-governed M2 PROJECT snapshot after candidate validation."""
    external_route = nomenclature_report.get("acceptance_profile") == M2_EXTERNAL_PROFILE
    coverage = nomenclature_report.get("external_screening" if external_route else "inventory_coverage", {})
    if (
        not nomenclature_report.get("valid")
        or not nomenclature_report.get("chinese_research_complete")
        or not coverage.get("valid")
        or not coverage.get("complete")
    ):
        raise PipelineError("Cannot capture M2 snapshot before complete valid N0-N1 research")
    if (
        nomenclature_report.get("english_work_started")
        or nomenclature_report.get("english_naming_complete")
    ):
        raise PipelineError("Cannot capture the M2-only snapshot after English work has started")
    for label, digest in (
        ("source critical", critical_sha256),
        ("Chinese projection", nomenclature_report.get("chinese_projection_sha256")),
    ):
        if not isinstance(digest, str) or not re.fullmatch(r"[A-F0-9]{64}", digest):
            raise PipelineError(f"Cannot capture M2 snapshot with invalid {label} SHA-256")
    if not isinstance(nomenclature_report.get("item_count"), int):
        raise PipelineError("Cannot capture M2 snapshot without an integer item count")

    receipts = validate_task_receipts(receipt_path)
    if not receipts["valid"]:
        raise PipelineError(
            "Cannot capture M2 snapshot from an invalid receipt registry: "
            + "; ".join(receipts["errors"][:8])
        )
    by_id = receipts["by_id"]
    adjudication_ids = [
        receipt_id
        for receipt_id, receipt in by_id.items()
        if receipt["role"] == "adjudicator"
        and receipt["stage"] == "M2"
        and receipt["scope_id"] == "PROJECT"
        and receipt["status"] == "accepted"
    ]
    if len(adjudication_ids) != 1:
        raise PipelineError(
            "M2 snapshot capture requires exactly one accepted PROJECT adjudication, "
            f"found {len(adjudication_ids)}"
        )
    adjudication_id = adjudication_ids[0]
    adjudication = by_id[adjudication_id]
    review_id = adjudication["review_of_receipt_id"]
    review = by_id.get(review_id)
    producer_id = review["review_of_receipt_id"] if review is not None else ""
    producer = by_id.get(producer_id)
    if review is None or producer is None:
        raise PipelineError("M2 PROJECT adjudication does not resolve a complete chain")
    chain_paths = (producer["output_path"], review["output_path"], adjudication["output_path"])
    if any(_receipt_output_path_is_staging(path) for path in chain_paths):
        raise PipelineError("M2 PROJECT chain still points into staging")

    actual_captured_at = captured_at or (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )
    if not _is_timezone_aware_iso8601(actual_captured_at):
        raise PipelineError("M2 snapshot captured_at must be timezone-aware ISO-8601")
    document = m2_nomenclature_snapshot_document(
        nomenclature_report,
        critical_sha256,
        producer_receipt_id=producer_id,
        review_receipt_id=review_id,
        adjudication_receipt_id=adjudication_id,
        dossier_path=producer["output_path"],
        captured_at=actual_captured_at,
    )
    subject_sha256 = governed_subject_sha256(document)
    chain_errors = validate_receipt_chain(
        receipts,
        producer_receipt_id=producer_id,
        review_receipt_id=review_id,
        adjudication_receipt_id=adjudication_id,
        stage="M2",
        scope_id="PROJECT",
        dossier_path=producer["output_path"],
        subject_sha256=subject_sha256,
    )
    if chain_errors:
        raise PipelineError(
            "M2 PROJECT receipt chain does not govern the current snapshot: "
            + "; ".join(chain_errors)
        )

    if output_path.exists():
        existing = load_json(output_path)
        if existing.get("status") == "captured":
            existing_report = validate_m2_nomenclature_snapshot(
                nomenclature_report,
                critical_sha256,
                snapshot_path=output_path,
                receipt_path=receipt_path,
            )
            if existing_report["complete"]:
                return existing_report
            raise PipelineError("Refusing to overwrite an invalid or stale captured M2 snapshot")
        replacing_stale = False
        if external_route and existing.get("status") == "stale":
            prior = nomenclature_report["external_screening"]["prior_snapshot"]
            if prior is None or prior["sha256"] != sha256_bytes(output_path.read_bytes()) or _m2_locked_reference(prior).resolve() == output_path.resolve():
                raise PipelineError("M2 v2 stale snapshot replacement requires its exact immutable archive")
            gate = load_json(GATE_PATH)
            if validate_editorial_decisions(gate).get("chinese_nomenclature_research_completed"):
                raise PipelineError("M2 v2 stale snapshot replacement requires the old M2 decision reopened")
            replacing_stale = True
        if existing.get("status") != "not-started" and not replacing_stale:
            raise PipelineError(
                f"Refusing to overwrite M2 snapshot status {existing.get('status')!r}"
            )

    staging_dir = ROOT / "build" / "staging"
    staging_dir.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        fd, temporary_name = tempfile.mkstemp(
            prefix="m2-snapshot-candidate-", suffix=".json", dir=staging_dir
        )
        os.close(fd)
        temporary_path = Path(temporary_name)
        write_json(temporary_path, document)
        report = validate_m2_nomenclature_snapshot(
            nomenclature_report,
            critical_sha256,
            snapshot_path=temporary_path,
            receipt_path=receipt_path,
        )
        if not report["valid"] or not report["complete"]:
            raise PipelineError(
                "M2 snapshot candidate failed final validation: "
                + "; ".join(report["errors"][:12])
            )
        atomic_write_bytes(output_path, temporary_path.read_bytes())
        return report
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def assemble_m2_n0_inventory_ledger(
    corpus: Corpus,
    item_owners: dict[str, dict[str, str]],
    *,
    output_path: Path = N0_INVENTORY_COVERAGE_PATH,
    receipt_path: Path = TASK_RECEIPTS_PATH,
) -> dict[str, Any]:
    """Atomically assemble N0 rows from accepted deterministic batch chains."""
    receipts = validate_task_receipts(receipt_path)
    if not receipts["valid"]:
        raise PipelineError(
            "Cannot assemble M2 N0 from an invalid receipt registry: "
            + "; ".join(receipts["errors"][:5])
        )
    by_id = receipts["by_id"]
    scopes_by_id = {
        scope["scope_id"]: scope for scope in chinese_alignment_scopes(corpus)
    }
    assembled_rows: list[dict[str, str]] = []
    batch_errors: list[str] = []
    for batch in m2_n0_inventory_batches(corpus):
        batch_id = batch["batch_id"]
        adjudication_ids = [
            receipt_id
            for receipt_id, receipt in by_id.items()
            if receipt.get("role") == "adjudicator"
            and receipt.get("stage") == "M2"
            and receipt.get("scope_id") == batch_id
            and receipt.get("status") == "accepted"
        ]
        if len(adjudication_ids) != 1:
            batch_errors.append(
                f"{batch_id}: expected exactly one accepted adjudication, found {len(adjudication_ids)}"
            )
            continue
        adjudication_id = adjudication_ids[0]
        adjudication_receipt = by_id[adjudication_id]
        review_id = adjudication_receipt.get("review_of_receipt_id", "")
        review_receipt = by_id.get(review_id)
        producer_id = (
            review_receipt.get("review_of_receipt_id", "")
            if review_receipt is not None
            else ""
        )
        producer_receipt = by_id.get(producer_id)
        if review_receipt is None or producer_receipt is None:
            batch_errors.append(f"{batch_id}: accepted receipt does not resolve a full chain")
            continue
        chain_paths = (
            producer_receipt.get("output_path", ""),
            review_receipt.get("output_path", ""),
            adjudication_receipt.get("output_path", ""),
        )
        if any(_receipt_output_path_is_staging(path) for path in chain_paths):
            batch_errors.append(f"{batch_id}: formal N0 chain still points into staging")
            continue
        dossier_path = producer_receipt.get("output_path", "")
        producer, read_errors = _read_m1_json_artifact(
            dossier_path, label=f"{batch_id} producer dossier"
        )
        if read_errors or producer is None:
            batch_errors.extend(f"{batch_id}: {error}" for error in read_errors)
            continue
        records = producer.get("scope_records")
        scope_ids = list(batch["scope_ids"])
        record_errors: list[str] = []
        indexed_records = _records_by_declared_scope_set(
            records,
            scope_ids,
            label=f"{batch_id} producer scope_records",
            errors=record_errors,
        )
        if record_errors:
            batch_errors.extend(record_errors)
            continue
        rows_by_scope: dict[str, dict[str, str]] = {}
        malformed = False
        for scope_id in scope_ids:
            _, record = indexed_records[scope_id]
            status = record.get("inventory_status")
            item_ids = record.get("item_ids")
            if status not in N0_INVENTORY_FINAL_STATUSES:
                batch_errors.append(f"{batch_id}/{scope_id}: inventory status must be final")
                malformed = True
                break
            if not isinstance(item_ids, list) or not all(
                isinstance(item_id, str) and item_id for item_id in item_ids
            ):
                batch_errors.append(f"{batch_id}/{scope_id}: item_ids must be non-empty strings")
                malformed = True
                break
            if len(item_ids) != len(set(item_ids)):
                batch_errors.append(f"{batch_id}/{scope_id}: duplicate item_ids")
                malformed = True
                break
            scope = scopes_by_id[scope_id]
            notes = record.get("notes")
            rows_by_scope[scope_id] = {
                "scope_id": scope_id,
                "kind": scope["kind"],
                "volume_id": scope["volume_id"],
                "inventory_status": status,
                "source_critical_sha256": scope["source_critical_sha256"],
                "review_batch_id": batch_id,
                "producer_receipt_id": producer_id,
                "review_receipt_id": review_id,
                "adjudication_receipt_id": adjudication_id,
                "dossier_path": dossier_path,
                "updated_at": adjudication_receipt["created_at"],
                "item_ids": ";".join(sorted(item_ids)),
                "notes": notes if isinstance(notes, str) else "",
            }
        if malformed:
            continue
        subject_sha256 = m2_n0_batch_subject_sha256(scope_ids, rows_by_scope)
        errors = validate_receipt_chain(
            receipts,
            producer_receipt_id=producer_id,
            review_receipt_id=review_id,
            adjudication_receipt_id=adjudication_id,
            stage="M2",
            scope_id=batch_id,
            dossier_path=dossier_path,
            subject_sha256=subject_sha256,
        )
        if not errors:
            errors.extend(
                validate_m2_n0_batch_artifacts(
                    corpus,
                    batch=batch,
                    rows_by_scope=rows_by_scope,
                    receipts=receipts,
                    producer_receipt_id=producer_id,
                    review_receipt_id=review_id,
                    adjudication_receipt_id=adjudication_id,
                    dossier_path=dossier_path,
                    subject_sha256=subject_sha256,
                )
            )
        if errors:
            batch_errors.extend(f"{batch_id}: {error}" for error in errors)
            continue
        assembled_rows.extend(rows_by_scope[scope_id] for scope_id in scope_ids)
    if batch_errors:
        raise PipelineError(
            "M2 N0 assembly failed before ledger write: "
            + "; ".join(batch_errors[:12])
        )
    if len(assembled_rows) != len(scopes_by_id):
        raise PipelineError(
            f"M2 N0 assembly produced {len(assembled_rows)} rows, expected {len(scopes_by_id)}"
        )
    candidate_text = "\n".join(
        [
            "\t".join(N0_INVENTORY_HEADER),
            *(
                "\t".join(row[field] for field in N0_INVENTORY_HEADER)
                for row in assembled_rows
            ),
        ]
    ) + "\n"
    staging_dir = ROOT / "build" / "staging"
    staging_dir.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            suffix=".tsv",
            prefix="m2-n0-assembled-",
            dir=staging_dir,
            delete=False,
        ) as handle:
            handle.write(candidate_text)
            temporary_path = Path(handle.name)
        report = validate_n0_inventory_coverage(
            corpus,
            item_owners,
            coverage_path=temporary_path,
            receipt_path=receipt_path,
        )
        if not report["valid"] or not report["complete"]:
            raise PipelineError(
                "Assembled M2 N0 candidate failed validation: "
                + "; ".join(report["errors"][:12])
            )
        atomic_write_text(output_path, candidate_text)
        return report
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def _preflight_m2_accepted_batch_bundle(receipt_path: Path) -> None:
    """Replay every exact M2 N0/N1 artifact before receipts become official."""
    if _m2_external_route(load_json(NOMENCLATURE_MANIFEST_PATH)):
        return _preflight_m2_external_receipts(receipt_path, project=False)
    config = load_config()
    _, _, lines, _ = read_and_validate_baseline(config)
    records, _ = apply_patches(lines, config)
    corpus = segment_corpus(records, lines, config)
    critical_text = "\r\n".join(record.text for record in records) + "\r\n"
    critical_sha256 = sha256_bytes(critical_text.encode("utf-8"))

    table_errors: list[str] = []
    item_rows = _load_nomenclature_table("items", table_errors)
    dossier_rows = _load_nomenclature_table("dossiers", table_errors)
    item_owners = _unique_nomenclature_ids(
        item_rows,
        table_name="items",
        id_field="item_id",
        pattern=r"NOM-[0-9]{6}",
        errors=table_errors,
    )
    if table_errors or not item_owners:
        raise PipelineError(
            "Cannot preflight M2 accepted artifacts without the formal item census: "
            + "; ".join(table_errors[:8])
        )

    receipts = validate_task_receipts(receipt_path)
    if not receipts["valid"]:
        raise PipelineError(
            "Cannot preflight M2 accepted artifacts from an invalid combined registry: "
            + "; ".join(receipts["errors"][:8])
        )
    accepted_scopes = {
        receipt["scope_id"]
        for receipt in receipts["by_id"].values()
        if receipt["stage"] == "M2"
        and receipt["role"] == "adjudicator"
        and receipt["status"] == "accepted"
    }
    expected_n0 = {batch["batch_id"] for batch in m2_n0_inventory_batches(corpus)}
    expected_n1 = {
        batch["batch_id"]
        for batch in m2_n1_research_batches(item_owners, dossier_rows)
    }
    actual_n0 = {scope_id for scope_id in accepted_scopes if scope_id.startswith("M2-N0-")}
    actual_n1 = {scope_id for scope_id in accepted_scopes if scope_id.startswith("M2-N1-")}
    if actual_n0 != expected_n0 or actual_n1 != expected_n1:
        raise PipelineError(
            "M2 accepted batch receipts must be merged as one complete exact bundle "
            f"(N0 {len(actual_n0)}/{len(expected_n0)}, "
            f"N1 {len(actual_n1)}/{len(expected_n1)})"
        )

    staging_parent = ROOT / "build" / "staging"
    staging_parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix="m2-receipt-preflight-", dir=staging_parent
    ) as name:
        candidate_dir = Path(name)
        for table_name in NOMENCLATURE_TABLE_SCHEMAS:
            source_path = NOMENCLATURE_DIR / f"{table_name}.tsv"
            atomic_write_bytes(
                candidate_dir / f"{table_name}.tsv", source_path.read_bytes()
            )
        candidate_manifest_path = candidate_dir / "manifest.json"
        atomic_write_bytes(
            candidate_manifest_path, NOMENCLATURE_MANIFEST_PATH.read_bytes()
        )
        candidate_coverage_path = candidate_dir / "n0-inventory-coverage.tsv"
        assemble_m2_n0_inventory_ledger(
            corpus,
            item_owners,
            output_path=candidate_coverage_path,
            receipt_path=receipt_path,
        )
        assemble_m2_n1_ledgers(
            corpus,
            critical_sha256,
            nomenclature_dir=candidate_dir,
            manifest_path=candidate_manifest_path,
            research_sources_path=RESEARCH_SOURCES_PATH,
            receipt_path=receipt_path,
            coverage_path=candidate_coverage_path,
        )


def _preflight_m2_project_receipts(receipt_path: Path) -> None:
    """Bind a PROJECT receipt chain to the final Chinese-only snapshot subject."""
    if _m2_external_route(load_json(NOMENCLATURE_MANIFEST_PATH)):
        return _preflight_m2_external_receipts(receipt_path, project=True)
    config = load_config()
    _, _, lines, _ = read_and_validate_baseline(config)
    records, _ = apply_patches(lines, config)
    corpus = segment_corpus(records, lines, config)
    critical_text = "\r\n".join(record.text for record in records) + "\r\n"
    critical_sha256 = sha256_bytes(critical_text.encode("utf-8"))
    nomenclature_report = validate_nomenclature(
        corpus, critical_sha256, receipt_path=receipt_path
    )
    external_route = nomenclature_report.get("acceptance_profile") == M2_EXTERNAL_PROFILE
    coverage = nomenclature_report.get("external_screening" if external_route else "inventory_coverage", {})
    if (
        not nomenclature_report.get("valid")
        or not nomenclature_report.get("chinese_research_complete")
        or not coverage.get("valid")
        or not coverage.get("complete")
        or nomenclature_report.get("english_work_started")
        or nomenclature_report.get("english_naming_complete")
    ):
        raise PipelineError(
            "M2 PROJECT receipts cannot be merged before the final Chinese-only "
            "N0-N1 projection is complete and valid"
        )
    receipts = validate_task_receipts(receipt_path)
    if not receipts["valid"]:
        raise PipelineError(
            "Cannot preflight M2 PROJECT receipts from an invalid combined registry: "
            + "; ".join(receipts["errors"][:8])
        )
    by_id = receipts["by_id"]
    adjudication_ids = [
        receipt_id
        for receipt_id, receipt in by_id.items()
        if receipt["stage"] == "M2"
        and receipt["scope_id"] == "PROJECT"
        and receipt["role"] == "adjudicator"
        and receipt["status"] == "accepted"
    ]
    if len(adjudication_ids) != 1:
        raise PipelineError(
            "M2 PROJECT receipt preflight requires exactly one accepted "
            f"adjudication, found {len(adjudication_ids)}"
        )
    adjudication_id = adjudication_ids[0]
    adjudication = by_id[adjudication_id]
    review_id = adjudication["review_of_receipt_id"]
    review = by_id.get(review_id)
    producer_id = review["review_of_receipt_id"] if review is not None else ""
    producer = by_id.get(producer_id)
    if review is None or producer is None:
        raise PipelineError("M2 PROJECT adjudication does not resolve a complete chain")
    chain_paths = (
        producer["output_path"],
        review["output_path"],
        adjudication["output_path"],
    )
    if any(_receipt_output_path_is_staging(path) for path in chain_paths):
        raise PipelineError("M2 PROJECT chain still points into staging")
    subject_sha256 = m2_nomenclature_snapshot_subject_sha256(
        nomenclature_report, critical_sha256
    )
    chain_errors = validate_receipt_chain(
        receipts,
        producer_receipt_id=producer_id,
        review_receipt_id=review_id,
        adjudication_receipt_id=adjudication_id,
        stage="M2",
        scope_id="PROJECT",
        dossier_path=producer["output_path"],
        subject_sha256=subject_sha256,
    )
    if chain_errors:
        raise PipelineError(
            "M2 PROJECT receipt preflight failed: " + "; ".join(chain_errors[:12])
        )


def command_m2_n0_assemble(_: argparse.Namespace) -> int:
    config = load_config()
    _, _, lines, _ = read_and_validate_baseline(config)
    records, _ = apply_patches(lines, config)
    corpus = segment_corpus(records, lines, config)
    table_errors: list[str] = []
    item_rows = _load_nomenclature_table("items", table_errors)
    item_owners = _unique_nomenclature_ids(
        item_rows,
        table_name="items",
        id_field="item_id",
        pattern=r"NOM-[0-9]{6}",
        errors=table_errors,
    )
    if table_errors:
        raise PipelineError("Cannot assemble M2 N0: " + "; ".join(table_errors[:8]))
    report = assemble_m2_n0_inventory_ledger(corpus, item_owners)
    print(
        f"M2 N0 ledger assembled atomically: {report['final_scope_count']} scopes / "
        f"{report['final_batch_count']} batches"
    )
    return 0


def command_m2_receipts_assemble(args: argparse.Namespace) -> int:
    report = assemble_m2_task_receipts(args.candidate)
    print(
        f"M2 receipts assembled atomically: {report['receipt_count']} total / "
        f"{report['accepted_chains']} accepted chains"
    )
    return 0


def command_m2_repair_assemble(args: argparse.Namespace) -> int:
    report = assemble_m2_repair(
        args.candidate_root,
        captured_at=args.captured_at,
        dry_run=args.dry_run,
        accepted_successor=args.accepted_successor,
        accidental_prewrite_recovery_manifest=(
            args.accidental_prewrite_recovery_manifest
        ),
    )
    if report.get("acceptance_profile") == M2_EXTERNAL_PROFILE:
        print(
            (
                "M2 v2 Chinese-only repair candidate validated without formal writes: "
                if report["dry_run"]
                else "M2 v2 Chinese-only repair assembled atomically: "
            )
            + f"{report['item_count']} items / "
            f"snapshot complete={report['snapshot_complete']} / "
            f"formal acceptance={report['formal_acceptance']}"
        )
        return 0
    print(
        (
            "M2 Chinese-only repair candidate validated without formal writes: "
            if report["dry_run"]
            else "M2 Chinese-only repair assembled atomically: "
        )
        + f"{report['item_count']} items / "
        f"{report['replacement_scope_count']} replacement scopes / "
        f"{report['formal_write_count']} formal files"
    )
    return 0


def command_m2_n1_assemble(_: argparse.Namespace) -> int:
    config = load_config()
    _, _, lines, _ = read_and_validate_baseline(config)
    records, _ = apply_patches(lines, config)
    corpus = segment_corpus(records, lines, config)
    critical_text = "\r\n".join(record.text for record in records) + "\r\n"
    critical_sha256 = sha256_bytes(critical_text.encode("utf-8"))
    report = assemble_m2_n1_ledgers(corpus, critical_sha256)
    print(
        f"M2 N1 ledgers assembled transactionally: "
        f"{report['accepted_m2_dossiers']} accepted item dossiers / "
        f"{report['assembled_batch_count']} batches"
    )
    return 0


def command_m2_snapshot_capture(_: argparse.Namespace) -> int:
    config = load_config()
    _, _, lines, _ = read_and_validate_baseline(config)
    records, _ = apply_patches(lines, config)
    corpus = segment_corpus(records, lines, config)
    critical_text = "\r\n".join(record.text for record in records) + "\r\n"
    critical_sha256 = sha256_bytes(critical_text.encode("utf-8"))
    nomenclature_report = validate_nomenclature(corpus, critical_sha256)
    report = capture_m2_nomenclature_snapshot(
        nomenclature_report, critical_sha256
    )
    print(
        "M2 Chinese-only snapshot captured atomically"
        if report["complete"]
        else "M2 Chinese-only snapshot remains incomplete"
    )
    return 0 if report["complete"] else 1


def command_m3_assemble(args: argparse.Namespace) -> int:
    report = assemble_m3_naming_system(
        args.candidate_root,
        candidate_receipts_path=args.receipts,
        successor_registry_path=args.successor_registry,
    )
    print(
        "M3 naming system assembled atomically: "
        f"{report['approved_renderings']} approved renderings / "
        f"{report['accepted_m3_batches']} declared packages / "
        f"{report['formal_write_count']} formal files"
    )
    return 0


def command_m3_receipts_assemble(args: argparse.Namespace) -> int:
    report = assemble_m3_task_receipts(args.candidate)
    print(
        f"M3 PROJECT receipts assembled atomically: {report['receipt_count']} total / "
        f"{report['accepted_chains']} accepted chains"
    )
    return 0


def command_receipts_assemble(args: argparse.Namespace) -> int:
    report = assemble_task_receipts(args.candidate)
    print(
        f"Receipts assembled atomically: {report['receipt_count']} total / "
        f"{report['accepted_chains']} accepted chains"
    )
    return 0


def command_m4_receipts_assemble(args: argparse.Namespace) -> int:
    report = assemble_m4_task_receipts(args.candidate)
    print(
        f"M4 receipts assembled atomically: {report['receipt_count']} total / "
        f"{report['accepted_chains']} accepted chains"
    )
    return 0


def command_m3_snapshot_capture(args: argparse.Namespace) -> int:
    _, _, _, _, corpus, critical_sha256 = _current_corpus_for_assembly()
    nomenclature_report = validate_nomenclature(corpus, critical_sha256)
    report = capture_m3_naming_snapshot(
        nomenclature_report, critical_sha256, replace_stale=args.replace_stale
    )
    print(
        "M3 English naming snapshot captured atomically"
        if report["complete"]
        else "M3 English naming snapshot remains incomplete"
    )
    return 0 if report["complete"] else 1


def command_doctor(_: argparse.Namespace) -> int:
    config = load_config()
    checks: list[tuple[str, bool, str]] = []
    doctor_corpus: Corpus | None = None
    try:
        manifest = validate_baseline_manifest(config)
        checks.append(
            (
                "baseline-manifest",
                True,
                manifest["current_clean_baseline"]["sha256"],
            )
        )
    except Exception as exc:
        checks.append(("baseline-manifest", False, str(exc)))
    try:
        _, _, lines, stats = read_and_validate_baseline(config)
        checks.append(("baseline", True, f"{stats['sha256']} / {len(lines)} lines"))
    except Exception as exc:
        checks.append(("baseline", False, str(exc)))
    try:
        patch_doc = load_json(ROOT / config["patches_path"])
        approved = validate_patch_ledger(patch_doc, config)
        checks.append(("patch-ledger", True, f"{len(approved)} approved records"))
    except Exception as exc:
        checks.append(("patch-ledger", False, str(exc)))
    try:
        receipt_report = validate_task_receipts()
        detail = (
            f"{receipt_report['receipt_count']} receipts / "
            f"{receipt_report['accepted_chains']} accepted adjudications"
        )
        if not receipt_report["valid"]:
            detail += "; " + "; ".join(receipt_report["errors"][:3])
        checks.append(("codex-task-receipts", receipt_report["valid"], detail))
    except Exception as exc:
        checks.append(("codex-task-receipts", False, str(exc)))
    try:
        _, diplomatic_text, lines, _ = read_and_validate_baseline(config)
        records, _ = apply_patches(lines, config)
        corpus = segment_corpus(records, lines, config)
        doctor_corpus = corpus
        termbase_report = validate_termbase(
            config,
            corpus,
            diplomatic_text,
            lines,
            records,
        )
        detail = (
            f"{termbase_report['canonical_owners']} canonical / "
            "legacy candidate count audit retired; not revalidated"
        )
        if not termbase_report["valid"]:
            detail += "; " + "; ".join(termbase_report["errors"][:3])
        checks.append(("termbase", termbase_report["valid"], detail))
    except Exception as exc:
        checks.append(("termbase", False, str(exc)))
    try:
        if doctor_corpus is None:
            raise PipelineError("corpus unavailable because an earlier source check failed")
        chinese_report = validate_chinese_alignment(doctor_corpus)
        detail = (
            f"{chinese_report['final_scope_count']} of "
            f"{chinese_report['scope_total']} final; "
            f"{len(chinese_report['errors'])} ledger errors"
        )
        checks.append(("chinese-alignment-ledger", chinese_report["valid"], detail))
    except Exception as exc:
        checks.append(("chinese-alignment-ledger", False, str(exc)))
    try:
        if doctor_corpus is None:
            raise PipelineError("corpus unavailable because an earlier source check failed")
        critical_text = "\r\n".join(record.text for record in records) + "\r\n"
        nomenclature_report = validate_nomenclature(
            doctor_corpus,
            sha256_bytes(critical_text.encode("utf-8")),
        )
        detail = (
            f"{nomenclature_report['item_count']} items / "
            f"Chinese={'complete' if nomenclature_report['chinese_research_complete'] else 'open'} / "
            f"English={'complete' if nomenclature_report['english_naming_complete'] else 'open'}"
        )
        checks.append(("nomenclature-ledgers", nomenclature_report["valid"], detail))
    except Exception as exc:
        checks.append(("nomenclature-ledgers", False, str(exc)))
    try:
        if doctor_corpus is None:
            raise PipelineError("corpus unavailable because an earlier source check failed")
        contract = validate_milestone_contract()
        volume_plan = validate_translation_volume_plan(doctor_corpus)
        if not volume_plan["valid"]:
            raise PipelineError("; ".join(volume_plan["errors"][:3]))
        critical_text = "\r\n".join(record.text for record in records) + "\r\n"
        critical_sha256 = sha256_bytes(critical_text.encode("utf-8"))
        m3_entry_authorized = _m4_entry_is_authorized(
            nomenclature_report,
            critical_sha256,
        )
        pilot = validate_pilot_approval(
            doctor_corpus,
            critical_sha256,
            entry_authorized=m3_entry_authorized,
        )
        style = validate_style_freeze(
            entry_authorized=m3_entry_authorized,
            pilot_report=pilot,
        )
        delivery = validate_delivery_gate()
        if not pilot["valid"] or not style["valid"]:
            raise PipelineError("pilot/style control documents are invalid")
        checks.append(
            (
                "milestone-controls",
                True,
                f"{contract['plan_id']} / {len(volume_plan['rows'])} volume checkpoints / "
                f"delivery decisions {len(delivery['decisions'])}",
            )
        )
    except Exception as exc:
        checks.append(("milestone-controls", False, str(exc)))
    try:
        if doctor_corpus is None:
            raise PipelineError("corpus unavailable because an earlier source check failed")
        target_issues = validate_translation_issues(doctor_corpus)
        checks.append(
            (
                "translation-issue-ledger",
                target_issues["valid"],
                f"{target_issues['issue_count']} total / "
                f"{target_issues['unresolved_high_severity_count']} unresolved high severity",
            )
        )
    except Exception as exc:
        checks.append(("translation-issue-ledger", False, str(exc)))
    try:
        connection = sqlite3.connect(":memory:")
        fts5 = bool(
            connection.execute(
                "SELECT sqlite_compileoption_used('ENABLE_FTS5')"
            ).fetchone()[0]
        )
        if fts5:
            connection.execute(
                "CREATE VIRTUAL TABLE probe USING fts5(body, tokenize='trigram')"
            )
        connection.close()
        checks.append(("sqlite-fts5-trigram", fts5, sqlite3.sqlite_version))
    except Exception as exc:
        checks.append(("sqlite-fts5-trigram", False, str(exc)))
    checks.append(("python", sys.version_info >= (3, 11), sys.version.split()[0]))
    for name, passed, detail in checks:
        print(f"[{'OK' if passed else 'FAIL'}] {name}: {detail}")
    return 0 if all(passed for _, passed, _ in checks) else 2


def command_build(_: argparse.Namespace) -> int:
    run_build()
    return 0


def command_audit(_: argparse.Namespace) -> int:
    audit, _ = run_build(quiet=True)
    print(audit_markdown(audit))
    return 0


def command_search(args: argparse.Namespace) -> int:
    config = load_config()
    db_path = ensure_corpus_search_index(config)
    connection = sqlite3.connect(f"{db_path.resolve().as_uri()}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    query = args.query
    limit = args.limit
    rows: list[sqlite3.Row]
    if len(query) >= 3:
        match_query = '"' + query.replace('"', '""') + '"'
        try:
            rows = connection.execute(
                """
                SELECT d.document_id, d.kind, d.stable_id, d.source_line,
                       d.text_critical, d.source_unit_id, d.volume_id,
                       u.declared_start, u.declared_end,
                       u.declared_occurrence, u.title_zh
                FROM search_fts f
                JOIN search_documents d ON d.document_id = f.document_id
                LEFT JOIN source_units u ON u.source_unit_id = d.source_unit_id
                WHERE search_fts MATCH ?
                ORDER BY d.source_line, d.document_id
                LIMIT ?
                """,
                (match_query, limit),
            ).fetchall()
        except sqlite3.OperationalError:
            rows = []
    else:
        rows = []
    if not rows:
        rows = connection.execute(
            """
            SELECT d.document_id, d.kind, d.stable_id, d.source_line,
                   d.text_critical, d.source_unit_id, d.volume_id,
                   u.declared_start, u.declared_end,
                   u.declared_occurrence, u.title_zh
            FROM search_documents d
            LEFT JOIN source_units u ON u.source_unit_id = d.source_unit_id
            WHERE d.text_critical LIKE ?
            ORDER BY d.source_line, d.document_id
            LIMIT ?
            """,
            (f"%{query}%", limit),
        ).fetchall()
    connection.close()
    if not rows:
        print("未找到。")
        return 1
    for row in rows:
        if row["source_unit_id"]:
            declared = (
                str(row["declared_start"])
                if row["declared_start"] == row["declared_end"]
                else f"{row['declared_start']}-{row['declared_end']}"
            )
            occurrence = (
                f"#{row['declared_occurrence']}"
                if row["declared_occurrence"] > 1
                else ""
            )
            context = (
                f"{row['volume_id']} ch.{declared}{occurrence} {row['title_zh']}"
            )
        elif row["volume_id"]:
            context = f"{row['volume_id']} volume heading"
        else:
            context = "front matter"
        print(
            f"{row['stable_id']} | {row['kind']} | {context} | "
            f"source line {row['source_line']}"
        )
        print(row["text_critical"])
    return 0


def command_gate(_: argparse.Namespace) -> int:
    config = load_config()
    gate_path = ROOT / config["build_dir"] / "reports" / "pretranslation-gate.json"
    if build_is_fresh(config):
        gate = load_json(gate_path)
    else:
        run_build(quiet=True)
        gate = load_json(gate_path)
    print("READY" if gate["ready_for_full_translation"] else "NOT READY")
    for blocker in gate["blockers"]:
        print(f"- {blocker}")
    return 0 if gate["ready_for_full_translation"] else 1


def _resolve_editorial_store(args: argparse.Namespace) -> Path | None:
    """Select content location once; never activate or accept that content.

    Explicit revision evidence is independent of the current-content default.
    Chinese corpus search likewise has no naming/target-content dependency.
    All other unconnected commands fail before entering their old read/write
    paths when a default is configured. No directory discovery or fallback.
    """
    args.editorial_source_kind = "legacy-workspace"
    args.editorial_config_sha256 = None
    if args.command == "editorial-revision-check" and getattr(args, "revision", None) is not None:
        return None
    explicit = getattr(args, "editorial_store", None)
    if explicit is not None:
        args.editorial_source_kind = "explicit-store"
        return explicit
    if args.command == "search":
        return None
    try:
        from scripts import editorial_delta
    except ModuleNotFoundError:
        import editorial_delta
    try:
        try:
            raw = (ROOT / "project.json").read_bytes()
        except FileNotFoundError:
            return None  # Preserve commands that previously needed no config.
        config = editorial_delta._json(raw)
        if not isinstance(config, dict):
            raise PipelineError("project.json must contain an object")
        if "editorial_store" not in config:
            return None
        name = config["editorial_store"]
        if not isinstance(name, str) or editorial_delta._relative(name).as_posix() != name:
            raise PipelineError("project.json editorial_store must be a canonical project-relative path")
        _, store = editorial_delta._editorial_store(ROOT, Path(name))
        if args.command not in {"nomenclature-qa", "translation-qa", "editorial-revision-check"}:
            raise PipelineError(
                f"{args.command} does not support configured editorial_store; "
                "refusing legacy literary reads/writes (no version activated)"
            )
    except (editorial_delta.EditorialDeltaError, OSError, TypeError, ValueError) as exc:
        raise PipelineError(f"editorial source configuration failed; no legacy fallback: {exc}") from exc
    args.editorial_source_kind = "project-config-store"
    args.editorial_config_sha256 = sha256_bytes(raw)
    return store


def _command_editorial_current_check(args: argparse.Namespace) -> int:
    """Consume one isolated current version; exit zero is mechanical-only.

    Historical locked chains remain evidence, not a new literary adjudication.
    This branch never invokes the old build/stage gates or installs anything.
    """
    try:
        from scripts import editorial_delta
    except ModuleNotFoundError:
        import editorial_delta
    try:
        loaded = editorial_delta.load_editorial_version_inputs(ROOT, args.editorial_store)
        inputs, publication = loaded["inputs"], loaded["publication"]
        manifest, view = publication["manifest"], loaded["current_view"]
        errors = list(inputs["errors"])
        tables, indexes = {}, {}
        for family, schemas in (("termbase", TERMBASE_TABLE_SCHEMAS),
                                ("nomenclature", NOMENCLATURE_TABLE_SCHEMAS)):
            for name, schema in schemas.items():
                label, rows = f"{family}/{name}", inputs[family][name]
                tables[label] = len(rows)
                index = {}
                for row in rows:
                    identity = row.get(schema[0])
                    if not identity or identity in index:
                        errors.append(f"{label}: missing/duplicate {schema[0]} {identity!r}")
                    else:
                        index[identity] = row
                indexes[label] = index
        item_table = indexes["nomenclature/items"]
        # Retirement is owned by the item inventory. Historical FORM/DOS rows
        # remain readable evidence; an old accepted status cannot reactivate it.
        historical_exit_ids = {item_id for item_id, row in item_table.items()
                               if row["research_status"] == "deprecated"}
        active_item_ids = set(item_table) - historical_exit_ids
        for name in NOMENCLATURE_TABLE_SCHEMAS:
            if name != "items":
                for row in inputs["nomenclature"][name]:
                    if row["item_id"] not in item_table:
                        errors.append(f"nomenclature/{name}: unknown current item {row['item_id']}")
        for table, field, target in (
            ("aliases", "entity_id", "entities"), ("relations", "subject_entity_id", "entities"),
            ("relations", "object_entity_id", "entities"), ("term-variants", "term_id", "terms"),
        ):
            for row in inputs["termbase"][table]:
                if row[field] not in indexes[f"termbase/{target}"]:
                    errors.append(f"termbase/{table}: unknown current {field} {row[field]}")
        effective = inputs["effective_items"]
        candidates = indexes["nomenclature/rendering-candidates"]
        approved = defaultdict(list)
        for row in candidates.values():
            if row["status"] == "approved":
                approved[row["item_id"]].append(row["rendering_id"])
        checked_selections, checked_uses, current_ids = 0, 0, set()
        for binding in effective["items"]:
            record, item_id = binding["item_record"], binding["item_id"]
            current_ids.add(item_id)
            if item_id not in item_table:
                errors.append(f"effective item is absent from current nomenclature: {item_id}")
            selected = record.get("selected_rendering_id")
            candidate = candidates.get(selected)
            projection = record.get("exact_current_projection")
            selection = projection.get("selection") if isinstance(projection, dict) else None
            design = record.get("n3_rendering_design")
            if (candidate is None or candidate["item_id"] != item_id
                    or approved[item_id] != [selected]
                    or not isinstance(selection, dict) or selection.get("item_id") != item_id
                    or selection.get("rendering_id") != selected
                    or selection.get("english_main") != candidate["english_form"]
                    or not isinstance(design, dict) or design.get("selected_rendering_id") != selected):
                errors.append(f"current rendering selection/item/English disagree: {item_id}")
            else:
                checked_selections += 1
            directive = record.get("actual_uses", {}).get("current_cultural_transfer_successor")
            if isinstance(directive, dict) and "current_asset_local_path" in directive:
                # The current loader has already verified explicit empty
                # inheritance against the real file and owning item.
                if directive.get("local_use_keys") != []:
                    checked_uses += len(select_current_local_uses(
                        view, directive["current_asset_local_path"], item_id, directive.get("local_use_keys", [])))
        if current_ids != active_item_ids:
            errors.append(
                "active nomenclature items differ from effective items: "
                f"missing active={sorted(active_item_ids - current_ids)}; "
                f"unexpected or historical-exit={sorted(current_ids - active_item_ids)}")
        chains = manifest.get("legacy_review_chains", [manifest["legacy_review_locks"]])
        successors = effective.get("local_successors", [])
        if not isinstance(chains, list) or len(chains) != len(successors) or not chains:
            raise PipelineError("current-input-mechanical-only: current successor/chain coverage differs")
        checked_chains = 0
        for locks, successor in zip(chains, successors):
            if not isinstance(locks, list) or len(locks) != 3:
                raise PipelineError("current-input-mechanical-only: a current successor lacks exact P/C/A locks")
            chain = editorial_delta.read_legacy_locked_review_chain(
                ROOT, *locks, evidence_view=loaded["evidence_view"])
            scope = successor.get("scope")
            if (not isinstance(scope, list) or len(scope) != len(set(scope))
                    or set(scope) != set(chain["scope"]) or not set(scope) <= current_ids
                    or successor.get("recorded_task_ids") != chain["recorded_task_ids"]
                    or successor.get("reports") != chain["reports"]
                    or successor.get("field_scope") != chain.get("field_scope")
                    or successor.get("adjudication_text") != chain["evidence_view"].read_text(chain["reports"][2]["path"])):
                errors.append("current successor differs from its actual locked historical P/C/A chain")
            else:
                checked_chains += 1
        view.verify()
        loaded["evidence_view"].verify()
        pointer_path = editorial_delta._inside(ROOT, Path(args.editorial_store) / "current.json")
        if sha256_bytes(pointer_path.read_bytes()) != publication["pointer_sha256"]:
            raise PipelineError("current-input-mechanical-only: current pointer changed during checking")
        config_sha256 = getattr(args, "editorial_config_sha256", None)
        if config_sha256 is not None and sha256_bytes((ROOT / "project.json").read_bytes()) != config_sha256:
            raise PipelineError("current-input-mechanical-only: editorial source configuration changed during checking")
        report = {
            "kind": "editorial-current-check", "command": args.command,
            "content_source": getattr(args, "editorial_source_kind", "explicit-store"),
            "coverage_kind": "current-input-mechanical-only",
            "status": "mechanical-pass" if not errors else "mechanical-fail",
            "candidate_only": True, "formal_acceptance": False, "full_literary_qa": False,
            "full_translation_qa": False, "default_consumers_switched": False,
            "pointer_sha256": publication["pointer_sha256"],
            "manifest_sha256": publication["manifest_ref"]["manifest_sha256"],
            "current_view_version_id": loaded["version_id"],
            "coverage": {
                "table_rows": tables, "effective_items": len(effective["items"]),
                "current_selected_renderings_checked": checked_selections,
                "active_nomenclature_items": len(active_item_ids),
                "historical_exit_items": len(historical_exit_ids),
                "active_items_match_effective": current_ids == active_item_ids,
                "historical_local_chains_checked": checked_chains,
                "current_local_uses_selected": checked_uses,
                "supplemental_records": {key: sum(len(row.get(key, [])) for row in inputs["local_successor_payloads"])
                                         for key in ("uses", "sources", "renderings")},
                "translation_boundary": inputs["translation_boundary"],
                "translation_units_read": len(inputs["translation_units"] or {}),
                "translation_metadata_read": inputs["metadata_translation"] is not None,
                "pilot_and_style_inputs_read": True,
            },
            "not_checked": ["full literary or stage QA", "translation sentence/source alignment QA",
                            "new naming acceptance and unchanged-item literary inheritance boundaries"],
            "exit_zero_means": "Only the stated current-input mechanical checks passed; no stage acceptance or translation readiness.",
            "errors": errors,
        }
    except (editorial_delta.EditorialDeltaError, OSError, ValueError, TypeError, KeyError) as exc:
        raise PipelineError(f"current-input-mechanical-only check failed: {exc}") from exc
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0 if not errors else 2


def command_translation_qa(args: argparse.Namespace) -> int:
    if getattr(args, "editorial_store", None) is not None:
        return _command_editorial_current_check(args)
    audit, _ = run_build(quiet=True)
    report = audit["translation_qa"]
    metadata = report.get("metadata", {})
    print(
        f"{'OK' if report['valid'] else 'FAIL'}: "
        f"{report['translation_files']} translation unit files"
    )
    print(
        "metadata: "
        + (
            f"{metadata.get('status')} / "
            f"{metadata.get('source_items_covered', 0)} of "
            f"{metadata.get('source_items_total', 0)} source items"
            if metadata.get("present")
            else f"not started / 0 of {metadata.get('source_items_total', 0)} source items"
        )
    )
    for warning in report["warnings"]:
        print(f"WARNING: {warning}")
    for warning in metadata.get("warnings", []):
        print(f"WARNING: metadata.json: {warning}")
    for error in report["errors"]:
        print(f"ERROR: {error}")
    for error in metadata.get("errors", []):
        print(f"ERROR: metadata.json: {error}")
    return 0 if report["valid"] else 2


def command_chinese_qa(_: argparse.Namespace) -> int:
    audit, _ = run_build(quiet=True)
    report = audit["chinese_alignment"]
    print(
        f"{'COMPLETE' if report['complete_for_translation'] else 'INCOMPLETE'}: "
        f"{report['final_scope_count']} of {report['scope_total']} scopes final; "
        f"{report['reviewed_scope_count']} entered review"
    )
    for warning in report["warnings"]:
        print(f"WARNING: {warning}")
    for error in report["errors"]:
        print(f"ERROR: {error}")
    if not report["valid"]:
        return 2
    return 0 if report["complete_for_translation"] else 1


def command_editorial_revision_check(args: argparse.Namespace) -> int:
    """Check a local revision's exact literary chain without building or publishing."""
    if getattr(args, "editorial_store", None) is not None:
        return _command_editorial_current_check(args)
    try:
        from scripts.editorial_delta import EditorialDeltaError, validate_revision_chain
    except ModuleNotFoundError:
        from editorial_delta import EditorialDeltaError, validate_revision_chain
    try:
        report = validate_revision_chain(ROOT, args.revision)
    except (EditorialDeltaError, OSError, ValueError) as exc:
        raise PipelineError(f"editorial revision check failed: {exc}") from exc
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0 if report.get("chain_accepted") and not report.get("errors") else 2


def command_nomenclature_qa(args: argparse.Namespace) -> int:
    if getattr(args, "editorial_store", None) is not None:
        return _command_editorial_current_check(args)
    audit, _ = run_build(quiet=True)
    report = audit["nomenclature"]
    m2_report = audit.get("m2_nomenclature", report)
    print(
        f"Chinese N0-N1: "
        f"{'COMPLETE' if m2_report['chinese_research_complete'] else 'INCOMPLETE'}; "
        f"English N2-N4: "
        f"{'COMPLETE' if report['english_naming_complete'] else 'INCOMPLETE'}; "
        f"{report['item_count']} items"
    )
    for warning in report["warnings"]:
        print(f"WARNING: {warning}")
    for error in report["errors"]:
        print(f"ERROR: {error}")
    if not report["valid"]:
        return 2
    return 0 if report["english_naming_complete"] else 1


def command_milestones(_: argparse.Namespace) -> int:
    config = load_config()
    report_path = ROOT / config["build_dir"] / "reports" / "milestones.json"
    if not build_is_fresh(config):
        run_build(quiet=True)
    report = load_json(report_path)
    print(milestones_markdown(report))
    return 0


def _write_deterministic_target_archive(
    archive_path: Path, entries: Sequence[dict[str, Any]]
) -> None:
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{archive_path.name}.", suffix=".tmp", dir=archive_path.parent
    )
    os.close(descriptor)
    temporary_path = Path(temporary_name)
    try:
        with zipfile.ZipFile(
            temporary_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
        ) as archive:
            for row in sorted(entries, key=lambda value: str(value["path"])):
                relative = str(row["path"])
                source_path = ROOT / relative
                if not source_path.exists():
                    raise PipelineError(
                        f"cannot freeze a target stage with missing file: {relative}"
                    )
                info = zipfile.ZipInfo(relative, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                archive.writestr(info, source_path.read_bytes())
        os.replace(temporary_path, archive_path)
    except Exception:
        try:
            temporary_path.unlink()
        except FileNotFoundError:
            pass
        raise


def command_freeze_stage(args: argparse.Namespace) -> int:
    audit, corpus = run_build(quiet=True)
    stage = args.stage.upper()
    report = load_json(ROOT / "build" / "reports" / "milestones.json")
    rows = {row["milestone_id"]: row for row in report["milestones"]}
    delivery = validate_delivery_gate()
    if stage == "M5":
        decision_name = "full_draft_accepted"
        prerequisite = "M4"
        quality_profile = "full-draft-v1"
        snapshot_path = M5_TARGET_SNAPSHOT_PATH
        archive_path = M5_TARGET_ARCHIVE_PATH
    else:
        decision_name = "bilingual_edit_approved"
        prerequisite = "M5"
        quality_profile = "bilingual-approved-v1"
        snapshot_path = M6_TARGET_SNAPSHOT_PATH
        archive_path = M6_TARGET_ARCHIVE_PATH
    if delivery["decisions"][decision_name]:
        raise PipelineError(
            f"{stage} is already editorially accepted; its historical receipt cannot be regenerated"
        )
    if rows[prerequisite]["state"] != "accepted":
        raise PipelineError(f"{stage} cannot freeze before {prerequisite} is accepted")
    translation_report = audit["translation_qa"]
    metadata_report = translation_report.get("metadata", {})
    issue_report = audit["translation_issues"]
    machine_facts = _stage_machine_facts(
        quality_profile=quality_profile,
        corpus=corpus,
        translation_report=translation_report,
        metadata_report=metadata_report,
        translation_issues=issue_report,
    )
    if not all(machine_facts.values()):
        failed = [name for name, passed in machine_facts.items() if not passed]
        raise PipelineError(f"{stage} quality profile is incomplete: {failed}")
    entries = _target_tree_entries(corpus)
    if any(row["sha256"] is None for row in entries):
        raise PipelineError(f"{stage} target tree contains missing files")
    _write_deterministic_target_archive(archive_path, entries)
    snapshot_document = {
        "schema_version": 1,
        "milestone_id": stage,
        "quality_profile": quality_profile,
        "status": "frozen",
        "source_critical_sha256": audit["critical"]["sha256"],
        "upstream_acceptance_digest": rows[prerequisite]["evidence_digest"],
        "translation_snapshot_sha256": _target_tree_digest(entries),
        "archive_path": archive_path.relative_to(ROOT).as_posix(),
        "archive_sha256": sha256_bytes(archive_path.read_bytes()),
        "file_count": len(entries),
        "files": sorted(entries, key=lambda row: str(row["path"])),
        "machine_facts": machine_facts,
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "notes": f"Reproducible {stage} target-stage archive awaiting Codex counter-review and adjudication.",
    }
    write_json(snapshot_path, snapshot_document)
    validated = validate_target_stage_snapshot(
        snapshot_path,
        milestone_id=stage,
        quality_profile=quality_profile,
        corpus=corpus,
        critical_sha256=audit["critical"]["sha256"],
        upstream_acceptance_digest=rows[prerequisite]["evidence_digest"],
        current_machine_facts=machine_facts,
        historical_acceptance=False,
        volume_plan=validate_translation_volume_plan(corpus),
    )
    if not validated["complete"]:
        raise PipelineError(
            f"generated {stage} receipt failed validation: {validated['errors'][:3]}"
        )
    print(
        f"{stage} stage frozen: {len(entries)} files / "
        f"archive SHA-256 {snapshot_document['archive_sha256']}"
    )
    print("The stage record, Codex counter-review/adjudication receipts, and required artifact locks remain separate acceptance evidence.")
    return 0


def command_master(_: argparse.Namespace) -> int:
    audit, corpus = run_build(quiet=True)
    milestone_report = load_json(ROOT / "build" / "reports" / "milestones.json")
    rows = {row["milestone_id"]: row for row in milestone_report["milestones"]}
    if rows["M6"]["state"] != "accepted":
        raise PipelineError("local master generation requires accepted M6")
    delivery = validate_delivery_gate()
    if delivery["decisions"]["local_master_accepted"]:
        raise PipelineError("the accepted local master cannot be regenerated in place")
    translation_report = audit["translation_qa"]
    metadata = translation_report.get("metadata", {})
    issue_report = audit["translation_issues"]
    current_checks = {
        "translation_qa_valid": bool(translation_report.get("valid")),
        "all_source_units_approved": sum(
            row.get("status") == "approved"
            and row.get("complete_source_coverage")
            and row.get("empty_english_segments") == 0
            for row in translation_report.get("files", [])
        )
        == len(corpus.units),
        "metadata_approved": bool(
            metadata.get("present")
            and metadata.get("status") == "approved"
            and metadata.get("complete_source_coverage")
            and metadata.get("empty_english_segments") == 0
            and translation_report.get("work_packages", {}).get("m6_complete")
        ),
        "translation_issue_ledger_valid": bool(issue_report.get("valid")),
        "no_unresolved_high_severity_target_text_blockers": (
            issue_report.get("unresolved_high_severity_count") == 0
        ),
    }
    if not all(current_checks.values()):
        failed = [name for name, passed in current_checks.items() if not passed]
        raise PipelineError(f"current target is not ready for master rendering: {failed}")
    target_snapshot = translation_snapshot_sha256()
    artifacts = build_expected_master_artifacts(
        corpus,
        critical_sha256=audit["critical"]["sha256"],
        translation_snapshot=target_snapshot,
    )
    for relative, data in artifacts.items():
        atomic_write_bytes(ROOT / relative, data)
    master_root = ROOT / "build" / "master"
    files = [
        {
            "path": path.relative_to(ROOT).as_posix(),
            "sha256": sha256_bytes(path.read_bytes()),
        }
        for path in sorted(master_root.rglob("*"))
        if path.is_file()
    ]
    checksum_document = {
        "schema_version": 1,
        "status": "frozen",
        "source_critical_sha256": audit["critical"]["sha256"],
        "translation_snapshot_sha256": target_snapshot,
        "files": files,
        "tree_sha256": sha256_text(
            json.dumps(
                files,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )
        ),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "notes": "Deterministically rendered local master awaiting final QA, Codex counter-review, and adjudication.",
    }
    write_json(LOCAL_MASTER_CHECKSUMS_PATH, checksum_document)
    print(f"Local master rendered: {len(files)} checksummed files")
    print(
        "Final QA, a Codex producer-counter-reviewer-adjudicator chain, "
        "the M7 decision, and artifact locks remain required for acceptance."
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Prepare, audit, align, and search the immutable Chinese novel source."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    doctor = subparsers.add_parser("doctor", help="Validate runtime and locked inputs")
    doctor.set_defaults(func=command_doctor)
    build = subparsers.add_parser("build", help="Build critical text, manifests, reports, and search index")
    build.set_defaults(func=command_build)
    audit = subparsers.add_parser("audit", help="Rebuild and print the Chinese source audit")
    audit.set_defaults(func=command_audit)
    search = subparsers.add_parser("search", help="Search the critical Chinese corpus")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=10)
    search.set_defaults(func=command_search)
    gate = subparsers.add_parser("gate", help="Evaluate readiness for full translation")
    gate.set_defaults(func=command_gate)
    translation_qa = subparsers.add_parser(
        "translation-qa", help="Validate target units, source hashes, and alignment"
    )
    translation_qa.add_argument("--editorial-store", type=Path,
                                help="Read an isolated current version; mechanical input checks only, not full translation QA")
    translation_qa.set_defaults(func=command_translation_qa)
    chinese_qa = subparsers.add_parser(
        "chinese-qa",
        help="Validate full-text Chinese alignment and proofreading coverage",
    )
    chinese_qa.set_defaults(func=command_chinese_qa)
    m1_assemble = subparsers.add_parser(
        "m1-assemble",
        help="Atomically assemble the final M1 ledger from accepted batch chains",
    )
    m1_assemble.set_defaults(func=command_m1_assemble)
    m2_n0_assemble = subparsers.add_parser(
        "m2-n0-assemble",
        help="Atomically assemble the final N0 ledger from accepted bounded batches",
    )
    m2_n0_assemble.set_defaults(func=command_m2_n0_assemble)
    m2_receipts_assemble = subparsers.add_parser(
        "m2-receipts-assemble",
        help="Validate and atomically merge a consolidated M2 receipt candidate",
    )
    m2_receipts_assemble.add_argument(
        "--candidate",
        type=Path,
        default=M2_CONSOLIDATED_RECEIPTS_PATH,
        help=(
            "candidate TSV (default: "
            "build/staging/nomenclature/m2-consolidated-receipts.tsv)"
        ),
    )
    m2_receipts_assemble.set_defaults(func=command_m2_receipts_assemble)
    m2_repair_assemble = subparsers.add_parser(
        "m2-repair-assemble",
        help=(
            "Atomically replace a stale captured M2 projection, lifecycle-close "
            "old chains, recapture its snapshot, and update the gate lock"
        ),
    )
    m2_repair_assemble.add_argument(
        "--candidate-root",
        type=Path,
        default=M2_REPAIR_CANDIDATE_ROOT,
        help=(
            "full candidate root containing nomenclature/, research/sources.tsv, "
            "and task-receipts.tsv "
            "(default: build/staging/nomenclature/m2-repair-candidate)"
        ),
    )
    m2_repair_assemble.add_argument(
        "--captured-at",
        default=None,
        help="optional timezone-aware snapshot evidence time",
    )
    m2_repair_assemble.add_argument(
        "--dry-run",
        action="store_true",
        help="validate the complete transaction without replacing formal files",
    )
    m2_repair_assemble.add_argument(
        "--accepted-successor",
        action="store_true",
        help="replace an exact accepted v2 M2 predecessor and atomically stale its M3/M4 dependents",
    )
    m2_repair_assemble.add_argument(
        "--accidental-prewrite-recovery-manifest",
        type=Path,
        default=None,
        help=(
            "recover only the exact hash-locked M2 accidental-prewrite predecessor "
            "plus M1 governance continuation; "
            "ordinary repair remains strict"
        ),
    )
    m2_repair_assemble.set_defaults(func=command_m2_repair_assemble)
    m2_n1_assemble = subparsers.add_parser(
        "m2-n1-assemble",
        help="Transactionally promote all accepted M2 N1 package chains",
    )
    m2_n1_assemble.set_defaults(func=command_m2_n1_assemble)
    m2_snapshot_capture = subparsers.add_parser(
        "m2-snapshot-capture",
        help="Capture the accepted Chinese-only M2 PROJECT snapshot atomically",
    )
    m2_snapshot_capture.set_defaults(func=command_m2_snapshot_capture)
    m3_assemble = subparsers.add_parser(
        "m3-assemble",
        help="Atomically promote a complete exact M3 table/termbase/receipt candidate",
    )
    m3_assemble.add_argument(
        "--candidate-root",
        type=Path,
        default=M3_CANDIDATE_ROOT,
        help=(
            "full candidate root containing nomenclature/, termbase/, research/sources.tsv "
            "and receipts.tsv (default: build/staging/nomenclature/m3-candidate)"
        ),
    )
    m3_assemble.add_argument(
        "--receipts",
        type=Path,
        default=None,
        help="batch receipt TSV override (default: <candidate-root>/receipts.tsv)",
    )
    m3_assemble.add_argument(
        "--successor-registry", type=Path, default=None,
        help="full lifecycle-and-append registry for an authorized local M3 successor; preserves unchanged chains",
    )
    m3_assemble.set_defaults(func=command_m3_assemble)
    m3_receipts_assemble = subparsers.add_parser(
        "m3-receipts-assemble",
        help="Validate and atomically merge the final M3 PROJECT receipt chain",
    )
    m3_receipts_assemble.add_argument(
        "--candidate",
        type=Path,
        default=M3_CONSOLIDATED_RECEIPTS_PATH,
        help=(
            "PROJECT receipt TSV (default: "
            "build/staging/nomenclature/m3-consolidated-receipts.tsv)"
        ),
    )
    m3_receipts_assemble.set_defaults(func=command_m3_receipts_assemble)
    m3_snapshot_capture = subparsers.add_parser(
        "m3-snapshot-capture",
        help="Capture the accepted M3 English naming PROJECT snapshot atomically",
    )
    m3_snapshot_capture.add_argument(
        "--replace-stale", action="store_true",
        help="replace only a stale snapshot with an exact archived predecessor and a new accepted PROJECT chain",
    )
    m3_snapshot_capture.set_defaults(func=command_m3_snapshot_capture)
    receipts_assemble = subparsers.add_parser(
        "receipts-assemble",
        help=(
            "Validate and atomically append receipt history from any milestone"
        ),
    )
    receipts_assemble.add_argument(
        "--candidate",
        type=Path,
        required=True,
        help="receipt TSV to append after full hash, lineage, and ID validation",
    )
    receipts_assemble.set_defaults(func=command_receipts_assemble)
    m4_receipts_assemble = subparsers.add_parser(
        "m4-receipts-assemble",
        help="Merge receipt history and finalize the chains selected by M4 controls",
    )
    m4_receipts_assemble.add_argument(
        "--candidate",
        type=Path,
        default=M4_CONSOLIDATED_RECEIPTS_PATH,
        help=(
            "M4 receipt TSV (default: "
            "build/staging/editorial/m4-consolidated-receipts.tsv)"
        ),
    )
    m4_receipts_assemble.set_defaults(func=command_m4_receipts_assemble)
    nomenclature_qa = subparsers.add_parser(
        "nomenclature-qa",
        help="Validate Chinese provenance research and later English naming design",
    )
    nomenclature_qa.add_argument("--editorial-store", type=Path,
                                 help="Read an isolated current version; mechanical input checks only, not stage acceptance")
    nomenclature_qa.set_defaults(func=command_nomenclature_qa)
    revision_check = subparsers.add_parser(
        "editorial-revision-check",
        help="Read-only check of a versioned local revision's exact P/C/A chain; does not build, accept a project, or publish",
    )
    revision_input = revision_check.add_mutually_exclusive_group()
    revision_input.add_argument("revision", nargs="?", type=Path, help="revision document inside this workspace")
    revision_input.add_argument("--editorial-store", type=Path,
                                help="Instead check the isolated current version and its locked legacy chains; mechanical-only")
    revision_check.set_defaults(func=command_editorial_revision_check)
    milestones = subparsers.add_parser(
        "milestones",
        help="Show computed project milestone states and evidence progress",
    )
    milestones.set_defaults(func=command_milestones)
    freeze_stage = subparsers.add_parser(
        "freeze-stage",
        help="Capture a replayable M5 or M6 target-stage archive before acceptance",
    )
    freeze_stage.add_argument("stage", choices=("M5", "M6", "m5", "m6"))
    freeze_stage.set_defaults(func=command_freeze_stage)
    master = subparsers.add_parser(
        "master",
        help="Render the canonical local master from an accepted M6 target tree",
    )
    master.set_defaults(func=command_master)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.editorial_store = _resolve_editorial_store(args)
        if (args.command == "editorial-revision-check" and args.editorial_store is None
                and args.revision is None):
            raise PipelineError("editorial-revision-check requires a revision, --editorial-store, or project.json editorial_store")
        return int(args.func(args))
    except PipelineError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        if exc.report is not None:
            print(json.dumps(exc.report, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
