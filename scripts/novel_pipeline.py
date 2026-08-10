#!/usr/bin/env python3
"""Deterministic source preparation, segmentation, audit, and search.

The immutable baseline is never written. Every critical-text change must be
declared in data/editorial/patches.json and anchored to the locked source hash.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sqlite3
import statistics
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Sequence


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "project.json"
TASK_RECEIPTS_PATH = ROOT / "data" / "governance" / "task-receipts.tsv"
M2_CONSOLIDATED_RECEIPTS_PATH = (
    ROOT / "data" / "nomenclature" / "staging" / "m2-consolidated-receipts.tsv"
)
GATE_PATH = ROOT / "data" / "editorial" / "gate.json"
MILESTONE_CONTRACT_PATH = ROOT / "data" / "editorial" / "milestones.json"
TRANSLATION_VOLUME_PLAN_PATH = (
    ROOT / "data" / "editorial" / "translation-volume-plan.tsv"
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
M2_NOMENCLATURE_SNAPSHOT_NOTES = (
    "Captured from the complete Chinese-only N0-N1 projection after exact Codex "
    "production, independent counter-review, and adjudication; English-stage fields "
    "and external novel translations remain excluded."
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
M1_ALIGNMENT_BATCH_DOSSIER_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "input_manifest_sha256",
    "subject_sha256",
    "scope_records",
}
M1_ALIGNMENT_SCOPE_RECORD_KEYS = {
    "scope_id",
    "scope_subject_sha256",
    "source_critical_sha256",
    "review_status",
    "issue_ids",
    "paragraph_count",
    "source_line_start",
    "source_line_end",
    "patch_ids",
    "checks",
    "findings",
    "disposition_rationale",
    "notes",
}
M1_ALIGNMENT_CHECK_KEYS = {
    "diplomatic_critical_checked",
    "adjacent_continuity_checked",
    "full_text_variants_checked",
    "heading_paragraph_quote_checked",
}
M1_ALIGNMENT_REVIEW_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "producer_receipt_id",
    "producer_output_sha256",
    "subject_sha256",
    "scope_reviews",
}
M1_ALIGNMENT_SCOPE_REVIEW_KEYS = {
    "scope_id",
    "scope_subject_sha256",
    "recommendation",
    "findings",
    "rationale",
}
M1_ALIGNMENT_ADJUDICATION_KEYS = {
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
M1_ALIGNMENT_SCOPE_ADJUDICATION_KEYS = {
    "scope_id",
    "scope_subject_sha256",
    "disposition",
    "rationale",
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
M2_N1_BATCH_MAX_ITEMS = 20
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
M2_N0_PRODUCER_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "input_manifest_sha256",
    "subject_sha256",
    "scope_records",
}
M2_N0_SCOPE_RECORD_KEYS = {
    "scope_id",
    "scope_subject_sha256",
    "source_critical_sha256",
    "inventory_status",
    "item_ids",
    "recall_routes",
    "candidate_boundaries",
    "exclusions",
    "findings",
    "rationale",
    "notes",
}
M2_N0_REVIEW_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "producer_receipt_id",
    "producer_output_sha256",
    "subject_sha256",
    "scope_reviews",
}
M2_N0_SCOPE_REVIEW_KEYS = {
    "scope_id",
    "scope_subject_sha256",
    "recommendation",
    "omission_challenges",
    "ownership_challenges",
    "source_question_challenges",
    "rationale",
}
M2_N0_ADJUDICATION_KEYS = {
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
M2_N0_SCOPE_ADJUDICATION_KEYS = {
    "scope_id",
    "scope_subject_sha256",
    "disposition",
    "rationale",
    "remaining_uncertainty",
}
M2_N1_PRODUCER_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "input_manifest_sha256",
    "subject_sha256",
    "item_records",
}
M2_N1_ITEM_RECORD_KEYS = {
    "item_id",
    "item_subject_sha256",
    "morphology",
    "novel_sense",
    "search_scope",
    "upstream_or_no_source",
    "counterexamples",
    "uncertainty_confidence",
    "alignment_issue_ids",
}
M2_N1_UPSTREAM_KEYS = {"disposition", "rationale"}
M2_N1_UPSTREAM_DISPOSITIONS = {
    "supported-upstream",
    "local-authorial-recombination",
    "no-upstream-after-search",
    "unresolvable-source",
}
M2_N1_REVIEW_KEYS = {
    "schema_version",
    "dossier_type",
    "stage",
    "batch_id",
    "producer_receipt_id",
    "producer_output_sha256",
    "subject_sha256",
    "item_reviews",
}
M2_N1_ITEM_REVIEW_KEYS = {
    "item_id",
    "item_subject_sha256",
    "recommendation",
    "morphology_challenge",
    "novel_sense_challenge",
    "search_challenge",
    "upstream_challenge",
    "counterexample_challenge",
    "uncertainty_challenge",
    "rationale",
}
M2_N1_ADJUDICATION_KEYS = {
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
M2_N1_ITEM_ADJUDICATION_KEYS = {
    "item_id",
    "item_subject_sha256",
    "disposition",
    "rationale",
    "remaining_uncertainty",
}
TASK_RECEIPT_HEADER = (
    "receipt_id",
    "task_id",
    "role",
    "stage",
    "scope_id",
    "input_sha256",
    "output_path",
    "output_sha256",
    "review_of_receipt_id",
    "context_policy",
    "status",
    "created_at",
    "notes",
)
TASK_RECEIPT_ROLES = {"producer", "counter-reviewer", "adjudicator"}
TASK_RECEIPT_CONTEXT_POLICIES = {
    "full-context",
    "isolated-context",
    "blind-review",
}
TASK_RECEIPT_STATUSES = {
    "completed",
    "accepted",
    "rework-required",
    "unresolved",
    "superseded",
    "stale",
}
PILOT_REQUIRED_CATEGORIES = (
    "normal-narrative",
    "combat-spatial",
    "cultivation-exposition",
    "poetic-philosophical",
    "classical-ritual",
    "dialogue",
    "name-types",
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
    "owner",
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
CANDIDATE_STATUSES = {
    "provisional",
    "freeze-candidate",
    "promoted",
    "deprecated",
}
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
    "candidates": (
        "candidate_id",
        "zh",
        "record_type",
        "category",
        "corpus_count",
        "first_source_unit",
        "first_source_line",
        "en_working",
        "review_status",
        "evidence_or_risk",
    ),
    "candidate-links": (
        "candidate_link_id",
        "candidate_id",
        "canonical_id",
        "relation_type",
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
        "data/nomenclature/manifest.json",
        "data/nomenclature/items.tsv",
        "data/nomenclature/english-precedents.tsv",
        "data/nomenclature/rendering-candidates.tsv",
        "data/nomenclature/name-analysis.tsv",
        "data/research/sources.tsv",
        "data/termbase/corpus-manifest.json",
        "data/termbase/candidates.tsv",
        "data/termbase/candidate-links.tsv",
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
    "producer_receipt_id",
    "review_receipt_id",
    "adjudication_receipt_id",
    "dossier_path",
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
    "producer_receipt_id",
    "review_receipt_id",
    "adjudication_receipt_id",
    "dossier_path",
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


def read_dossier_subject_sha256(path: Path) -> str | None:
    """Read the governed subject digest declared by a producer dossier."""
    try:
        raw = path.read_text(encoding="utf-8")
    except (FileNotFoundError, UnicodeDecodeError, OSError):
        return None
    value: Any = None
    if path.suffix.lower() == ".json":
        try:
            document = json.loads(raw)
        except json.JSONDecodeError:
            return None
        if isinstance(document, dict):
            value = document.get("subject_sha256")
    else:
        matches = re.findall(
            r"(?m)^subject_sha256:\s*`?([A-F0-9]{64})`?\s*$", raw
        )
        if len(matches) == 1:
            value = matches[0]
    return value if isinstance(value, str) and re.fullmatch(r"[A-F0-9]{64}", value) else None


def _receipt_output_path_is_staging(output_path: str) -> bool:
    """Reject staging paths after case-folded, junction-aware normalization."""
    try:
        candidate = (ROOT / Path(output_path)).resolve()
    except (OSError, RuntimeError, ValueError):
        return True
    candidate_key = os.path.normcase(str(candidate))
    for staging_root in (
        NOMENCLATURE_DIR / "staging",
        ROOT / "build" / "staging",
    ):
        staging_key = os.path.normcase(str(staging_root.resolve()))
        if candidate_key == staging_key or candidate_key.startswith(
            staging_key + os.sep
        ):
            return True
    return False


def build_input_fingerprint(config: dict[str, Any]) -> str:
    """Hash every tracked input that can change a generated report or index."""
    paths = [
        CONFIG_PATH,
        Path(__file__).resolve(),
        TASK_RECEIPTS_PATH,
        ROOT / "data" / "governance" / "schema.md",
        ROOT / "docs" / "editorial" / "codex-governance.md",
        ROOT / "schemas" / "translation-unit.schema.json",
        ROOT / "schemas" / "metadata-translation.schema.json",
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
        TERMBASE_MANIFEST_PATH,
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


def validate_task_receipts(
    receipt_path: Path | None = None,
) -> dict[str, Any]:
    """Validate Codex production -> counter-review -> adjudication receipts."""
    path = receipt_path or TASK_RECEIPTS_PATH
    errors: list[str] = []
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            raw_rows = list(csv.reader(handle, delimiter="\t"))
    except FileNotFoundError:
        return {
            "valid": False,
            "receipt_count": 0,
            "accepted_chains": 0,
            "by_id": {},
            "errors": [f"required Codex task receipt registry is missing: {path}"],
        }
    if not raw_rows or tuple(raw_rows[0]) != TASK_RECEIPT_HEADER:
        return {
            "valid": False,
            "receipt_count": 0,
            "accepted_chains": 0,
            "by_id": {},
            "errors": [
                f"{path.name}: header must be {list(TASK_RECEIPT_HEADER)}"
            ],
        }
    by_id: dict[str, dict[str, str]] = {}
    output_owners: dict[str, str] = {}
    for row_number, values in enumerate(raw_rows[1:], start=2):
        prefix = f"{path.name}:{row_number}"
        if len(values) != len(TASK_RECEIPT_HEADER):
            errors.append(f"{prefix}: expected {len(TASK_RECEIPT_HEADER)} fields")
            continue
        row = dict(zip(TASK_RECEIPT_HEADER, values, strict=True))
        receipt_id = row["receipt_id"]
        if not re.fullmatch(r"RCP-[0-9]{8}-[0-9]{4}", receipt_id):
            errors.append(f"{prefix}: invalid receipt_id {receipt_id!r}")
        elif receipt_id in by_id:
            errors.append(f"{prefix}: duplicate receipt_id {receipt_id}")
        by_id[receipt_id] = row
        if not re.fullmatch(r"/root(?:/[a-z0-9_]+)*", row["task_id"]):
            errors.append(f"{prefix}: task_id must be a canonical /root Codex task path")
        if row["role"] not in TASK_RECEIPT_ROLES:
            errors.append(f"{prefix}: invalid role {row['role']!r}")
        if not re.fullmatch(r"M[0-7]", row["stage"]):
            errors.append(f"{prefix}: stage must be a canonical milestone ID M0-M7")
        if not row["scope_id"].strip():
            errors.append(f"{prefix}: scope_id is required")
        for field_name in ("input_sha256", "output_sha256"):
            if not re.fullmatch(r"[A-F0-9]{64}", row[field_name]):
                errors.append(f"{prefix}: invalid {field_name}")
        output_value = row["output_path"]
        if (
            not output_value
            or "\\" in output_value
            or Path(output_value).is_absolute()
        ):
            errors.append(f"{prefix}: output_path must be workspace-relative")
        else:
            output_path = (ROOT / output_value).resolve()
            try:
                output_path.relative_to(ROOT.resolve())
            except ValueError:
                errors.append(f"{prefix}: output_path escapes the workspace")
            else:
                if output_path.suffix.lower() not in {".md", ".json"}:
                    errors.append(f"{prefix}: output_path must be a readable dossier")
                relative_output = output_path.relative_to(ROOT.resolve()).as_posix()
                if not relative_output.startswith(("data/", "docs/")):
                    errors.append(f"{prefix}: output dossier must be under data/ or docs/")
                if output_path == path.resolve():
                    errors.append(f"{prefix}: receipt registry cannot be its own output")
                prior_owner = output_owners.get(relative_output)
                if prior_owner is not None and prior_owner != receipt_id:
                    errors.append(
                        f"{prefix}: output_path is already owned by receipt {prior_owner}"
                    )
                output_owners[relative_output] = receipt_id
                actual_hash = (
                    sha256_bytes(output_path.read_bytes()) if output_path.exists() else None
                )
                if actual_hash != row["output_sha256"]:
                    errors.append(f"{prefix}: output dossier is missing or has drifted")
                if output_path.exists():
                    try:
                        readable_text = output_path.read_text(encoding="utf-8")
                    except (UnicodeDecodeError, OSError):
                        errors.append(f"{prefix}: output dossier must be readable UTF-8")
                    else:
                        if len(readable_text.strip()) < 100:
                            errors.append(f"{prefix}: output dossier is not substantive")
        if row["context_policy"] not in TASK_RECEIPT_CONTEXT_POLICIES:
            errors.append(
                f"{prefix}: invalid context_policy {row['context_policy']!r}"
            )
        if row["status"] not in TASK_RECEIPT_STATUSES:
            errors.append(f"{prefix}: invalid status {row['status']!r}")
        if not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z",
            row["created_at"],
        ):
            errors.append(f"{prefix}: created_at must be UTC RFC-3339 with seconds")
        role = row["role"]
        if role == "producer":
            subject_path = (
                (ROOT / output_value).resolve()
                if output_value and not Path(output_value).is_absolute()
                else None
            )
            subject_digest = (
                read_dossier_subject_sha256(subject_path)
                if subject_path is not None
                else None
            )
            if subject_digest is None:
                errors.append(
                    f"{prefix}: producer dossier must declare exactly one subject_sha256"
                )
            row["_subject_sha256"] = subject_digest or ""
        if role == "producer":
            if row["review_of_receipt_id"]:
                errors.append(f"{prefix}: producer cannot review another receipt")
            if row["context_policy"] != "full-context":
                errors.append(f"{prefix}: producer must use full-context")
            if row["status"] not in {"completed", "superseded", "stale"}:
                errors.append(f"{prefix}: invalid producer status")
        elif role == "counter-reviewer":
            if not row["review_of_receipt_id"]:
                errors.append(f"{prefix}: counter-reviewer must name the producer receipt")
            if row["context_policy"] not in {"isolated-context", "blind-review"}:
                errors.append(f"{prefix}: counter-review must isolate its context")
            if row["status"] not in {"completed", "superseded", "stale"}:
                errors.append(f"{prefix}: invalid counter-reviewer status")
        elif role == "adjudicator":
            if not row["review_of_receipt_id"]:
                errors.append(f"{prefix}: adjudicator must name the counter-review receipt")
            if row["context_policy"] != "full-context":
                errors.append(f"{prefix}: adjudicator must reconcile with full-context")
            if row["status"] not in {
                "accepted",
                "rework-required",
                "unresolved",
                "superseded",
                "stale",
            }:
                errors.append(f"{prefix}: invalid adjudicator status")
    children_by_parent: defaultdict[str, list[str]] = defaultdict(list)
    for receipt_id, row in by_id.items():
        parent_id = row["review_of_receipt_id"]
        if not parent_id:
            continue
        children_by_parent[parent_id].append(receipt_id)
        parent = by_id.get(parent_id)
        if parent is None:
            errors.append(f"{path.name}: {receipt_id} reviews unknown {parent_id}")
            continue
        expected_parent_role = (
            "producer" if row["role"] == "counter-reviewer" else "counter-reviewer"
        )
        if parent["role"] != expected_parent_role:
            errors.append(f"{path.name}: {receipt_id} reviews the wrong role")
        if (row["stage"], row["scope_id"]) != (
            parent["stage"],
            parent["scope_id"],
        ):
            errors.append(f"{path.name}: {receipt_id} changes stage or scope")
        if row["input_sha256"] != parent["output_sha256"]:
            errors.append(f"{path.name}: {receipt_id} input hash breaks the chain")
        child_path = (ROOT / row["output_path"]).resolve()
        try:
            child_text = child_path.read_text(encoding="utf-8")
        except (FileNotFoundError, UnicodeDecodeError, OSError):
            child_text = ""
        if parent_id not in child_text:
            errors.append(
                f"{path.name}: {receipt_id} output does not identify upstream receipt {parent_id}"
            )
        if row["role"] == "adjudicator":
            producer_id = parent.get("review_of_receipt_id", "")
            if producer_id and producer_id not in child_text:
                errors.append(
                    f"{path.name}: {receipt_id} adjudication does not identify producer receipt {producer_id}"
                )
            if row["status"] not in child_text:
                errors.append(
                    f"{path.name}: {receipt_id} output does not record disposition {row['status']}"
                )
    for parent_id, child_ids in sorted(children_by_parent.items()):
        if len(child_ids) > 1:
            errors.append(
                f"{path.name}: {parent_id} has multiple downstream review children {child_ids}; rework requires a new producer and a new chain"
            )
    accepted_chains = sum(
        row["role"] == "adjudicator" and row["status"] == "accepted"
        for row in by_id.values()
    )
    return {
        "valid": not errors,
        "receipt_count": len(by_id),
        "accepted_chains": accepted_chains,
        "by_id": by_id,
        "errors": errors,
    }


def validate_receipt_chain(
    receipts: dict[str, Any],
    *,
    producer_receipt_id: str,
    review_receipt_id: str,
    adjudication_receipt_id: str,
    stage: str,
    scope_id: str,
    dossier_path: str,
    adjudication_status: str = "accepted",
    subject_sha256: str | None = None,
) -> list[str]:
    """Return chain errors without pretending to evaluate the literary judgment."""
    errors: list[str] = []
    if not receipts.get("valid"):
        return ["task receipt registry is invalid"]
    by_id = receipts.get("by_id", {})
    ids = (producer_receipt_id, review_receipt_id, adjudication_receipt_id)
    if not all(isinstance(value, str) and value for value in ids):
        return ["producer, counter-review, and adjudication receipts are required"]
    rows = [by_id.get(value) for value in ids]
    if any(row is None for row in rows):
        return ["one or more task receipt IDs are unknown"]
    producer, reviewer, adjudicator = rows
    assert producer is not None and reviewer is not None and adjudicator is not None
    if [producer["role"], reviewer["role"], adjudicator["role"]] != [
        "producer",
        "counter-reviewer",
        "adjudicator",
    ]:
        errors.append("receipt roles must be producer -> counter-reviewer -> adjudicator")
    if len({producer["task_id"], reviewer["task_id"], adjudicator["task_id"]}) != 3:
        errors.append("production, counter-review, and adjudication require distinct Codex tasks")
    if any(row["stage"] != stage or row["scope_id"] != scope_id for row in rows):
        errors.append("receipt chain stage or scope does not match the governed artifact")
    if reviewer["review_of_receipt_id"] != producer_receipt_id:
        errors.append("counter-review receipt does not review the producer receipt")
    if adjudicator["review_of_receipt_id"] != review_receipt_id:
        errors.append("adjudication receipt does not review the counter-review receipt")
    if producer["status"] != "completed" or reviewer["status"] != "completed":
        errors.append("producer and counter-review receipts must be completed")
    if adjudicator["status"] != adjudication_status:
        errors.append(
            f"adjudicator disposition must be {adjudication_status}, "
            f"not {adjudicator['status']}"
        )
    if len({producer["output_path"], reviewer["output_path"], adjudicator["output_path"]}) != 3:
        errors.append("production, counter-review, and adjudication outputs must be distinct")
    if producer["output_path"] != dossier_path:
        errors.append("dossier_path must identify the producer's literary dossier")
    if subject_sha256 is not None and producer.get("_subject_sha256") != subject_sha256:
        errors.append("producer dossier subject_sha256 does not match the governed payload")
    return errors


def validate_producer_receipt(
    receipts: dict[str, Any],
    *,
    producer_receipt_id: str,
    stage: str,
    scope_id: str,
    dossier_path: str,
    subject_sha256: str | None = None,
) -> list[str]:
    row = receipts.get("by_id", {}).get(producer_receipt_id)
    if row is None:
        return ["producer receipt is missing or unknown"]
    errors: list[str] = []
    if row["role"] != "producer" or row["status"] != "completed":
        errors.append("producer receipt is not a completed production task")
    if row["stage"] != stage or row["scope_id"] != scope_id:
        errors.append("producer receipt stage or scope does not match")
    if row["output_path"] != dossier_path:
        errors.append("dossier_path must identify the producer's output")
    if subject_sha256 is not None and row.get("_subject_sha256") != subject_sha256:
        errors.append("producer dossier subject_sha256 does not match the governed payload")
    return errors


def validate_task_receipt_role(
    receipts: dict[str, Any],
    *,
    receipt_id: str,
    role: str,
    stage: str,
    scope_id: str,
    allowed_statuses: set[str],
) -> list[str]:
    """Validate a single receipt reference without treating it as acceptance."""
    row = receipts.get("by_id", {}).get(receipt_id)
    if row is None:
        return ["task receipt is missing or unknown"]
    errors: list[str] = []
    if row["role"] != role:
        errors.append(f"task receipt must have role {role}")
    if row["status"] not in allowed_statuses:
        errors.append(
            "task receipt status must be one of " + ", ".join(sorted(allowed_statuses))
        )
    if row["stage"] != stage or row["scope_id"] != scope_id:
        errors.append("task receipt stage or scope does not match")
    return errors


def validate_adjudication_receipt(
    receipts: dict[str, Any],
    *,
    adjudication_receipt_id: str,
    stage: str,
    scope_id: str,
    subject_sha256: str | None = None,
) -> list[str]:
    """Resolve and validate the full chain behind one accepted adjudication ID."""
    by_id = receipts.get("by_id", {})
    adjudicator = by_id.get(adjudication_receipt_id)
    if adjudicator is None:
        return ["adjudication receipt is missing or unknown"]
    review_receipt_id = adjudicator.get("review_of_receipt_id", "")
    reviewer = by_id.get(review_receipt_id)
    if reviewer is None:
        return ["adjudication receipt does not resolve to a counter-review receipt"]
    producer_receipt_id = reviewer.get("review_of_receipt_id", "")
    producer = by_id.get(producer_receipt_id)
    if producer is None:
        return ["counter-review receipt does not resolve to a producer receipt"]
    return validate_receipt_chain(
        receipts,
        producer_receipt_id=producer_receipt_id,
        review_receipt_id=review_receipt_id,
        adjudication_receipt_id=adjudication_receipt_id,
        stage=stage,
        scope_id=scope_id,
        dossier_path=producer.get("output_path", ""),
        subject_sha256=subject_sha256,
    )


def resolve_accepted_receipt_scope(
    receipts: dict[str, Any], *, stage: str, scope_id: str, subject_sha256: str | None = None
) -> dict[str, Any]:
    """Resolve the one current accepted chain for a milestone scope."""
    candidates = [
        receipt_id
        for receipt_id, row in receipts.get("by_id", {}).items()
        if row.get("role") == "adjudicator"
        and row.get("status") == "accepted"
        and row.get("stage") == stage
        and row.get("scope_id") == scope_id
    ]
    errors: list[str] = []
    if len(candidates) != 1:
        errors.append(
            f"expected exactly one accepted adjudication for {stage}/{scope_id}, found {len(candidates)}"
        )
    elif receipts.get("valid"):
        errors.extend(
            validate_adjudication_receipt(
                receipts,
                adjudication_receipt_id=candidates[0],
                stage=stage,
                scope_id=scope_id,
                subject_sha256=subject_sha256,
            )
        )
    else:
        errors.append("task receipt registry is invalid")
    return {
        "valid": not errors,
        "adjudication_receipt_id": candidates[0] if len(candidates) == 1 else None,
        "errors": errors,
    }


def validate_codex_artifact_receipts(
    document: dict[str, Any],
    receipts: dict[str, Any],
    *,
    stage: str,
    scope_id: str,
    producer_required: bool = False,
    review_required: bool = False,
    acceptance_required: bool = False,
    validate_references: bool = True,
    subject_sha256: str | None = None,
) -> dict[str, Any]:
    """Validate the uniform receipt fields for one literary artifact.

    A partial workflow may legitimately lack downstream receipts.  Once a
    reference is present, however, it must resolve to the expected role,
    stage, scope, and predecessor.  Final acceptance always requires the full
    producer -> counter-reviewer -> adjudicator chain.
    """
    errors: list[str] = []
    receipt_ids: dict[str, str] = {}
    roles = {
        "producer_receipt_id": "producer",
        "review_receipt_id": "counter-reviewer",
        "adjudication_receipt_id": "adjudicator",
    }
    for field_name in roles:
        value = document.get(field_name)
        if value is None:
            receipt_ids[field_name] = ""
        elif not isinstance(value, str):
            errors.append(f"{field_name} must be null or a Codex receipt ID")
            receipt_ids[field_name] = ""
        else:
            normalized = value.strip()
            receipt_ids[field_name] = normalized
            if value != normalized:
                errors.append(f"{field_name} must not contain surrounding whitespace")
            if not re.fullmatch(r"RCP-[0-9]{8}-[0-9]{4}", normalized):
                errors.append(f"{field_name} must match RCP-YYYYMMDD-NNNN")

    dossier_value = document.get("dossier_path")
    if dossier_value is None:
        dossier_path = ""
    elif not isinstance(dossier_value, str):
        errors.append("dossier_path must be null or a repository-relative path")
        dossier_path = ""
    else:
        dossier_path = dossier_value.strip()
        if dossier_value != dossier_path:
            errors.append("dossier_path must not contain surrounding whitespace")
        if not re.fullmatch(r"(?:data|docs)/.+", dossier_path):
            errors.append("dossier_path must be a non-empty data/ or docs/ path")

    producer_id = receipt_ids["producer_receipt_id"]
    review_id = receipt_ids["review_receipt_id"]
    adjudication_id = receipt_ids["adjudication_receipt_id"]
    if (review_id or adjudication_id) and not producer_id:
        errors.append("downstream receipts require producer_receipt_id")
    if adjudication_id and not review_id:
        errors.append("adjudication_receipt_id requires review_receipt_id")
    if (producer_id or review_id or adjudication_id) and not dossier_path:
        errors.append("receipt references require dossier_path")
    if dossier_path and not producer_id:
        errors.append("dossier_path requires producer_receipt_id")

    if producer_required and not producer_id:
        errors.append("producer_receipt_id is required at this workflow stage")
    if review_required and not review_id:
        errors.append("review_receipt_id is required at this workflow stage")
    if acceptance_required and not adjudication_id:
        errors.append("adjudication_receipt_id is required for acceptance")

    if (
        validate_references
        and not acceptance_required
        and producer_id
        and dossier_path
    ):
        errors.extend(
            validate_producer_receipt(
                receipts,
                producer_receipt_id=producer_id,
                stage=stage,
                scope_id=scope_id,
                dossier_path=dossier_path,
                subject_sha256=subject_sha256,
            )
        )
    if validate_references and not acceptance_required and review_id:
        errors.extend(
            validate_task_receipt_role(
                receipts,
                receipt_id=review_id,
                role="counter-reviewer",
                stage=stage,
                scope_id=scope_id,
                allowed_statuses={"completed"},
            )
        )
        review_row = receipts.get("by_id", {}).get(review_id)
        if (
            review_row is not None
            and review_row.get("review_of_receipt_id") != producer_id
        ):
            errors.append("review_receipt_id does not review producer_receipt_id")
    if validate_references and adjudication_id and not acceptance_required:
        errors.extend(
            validate_task_receipt_role(
                receipts,
                receipt_id=adjudication_id,
                role="adjudicator",
                stage=stage,
                scope_id=scope_id,
                allowed_statuses={"accepted", "rework-required", "unresolved"},
            )
        )
        adjudication_row = receipts.get("by_id", {}).get(adjudication_id)
        if (
            adjudication_row is not None
            and adjudication_row.get("review_of_receipt_id") != review_id
        ):
            errors.append(
                "adjudication_receipt_id does not review review_receipt_id"
            )

    chain_errors: list[str] = []
    if acceptance_required:
        chain_errors = validate_receipt_chain(
            receipts,
            producer_receipt_id=producer_id,
            review_receipt_id=review_id,
            adjudication_receipt_id=adjudication_id,
            stage=stage,
            scope_id=scope_id,
            dossier_path=dossier_path,
            subject_sha256=subject_sha256,
        )
        errors.extend(chain_errors)
    return {
        "valid": not errors,
        "producer_receipt_present": bool(producer_id),
        "review_receipt_present": bool(review_id),
        "adjudication_receipt_present": bool(adjudication_id),
        "receipt_chain_accepted": bool(
            acceptance_required
            and receipts.get("valid")
            and not chain_errors
            and not errors
        ),
        "errors": errors,
    }


def _load_termbase_table(
    termbase_dir: Path,
    table_name: str,
    errors: list[str],
) -> list[dict[str, str]]:
    """Read one TSV using an exact, version-controlled header contract."""
    path = termbase_dir / f"{table_name}.tsv"
    expected_header = TERMBASE_TABLE_SCHEMAS[table_name]
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            raw_rows = list(csv.reader(handle, delimiter="\t"))
    except FileNotFoundError:
        errors.append(f"{path.relative_to(ROOT)}: required table is missing")
        return []
    if not raw_rows:
        errors.append(f"{path.relative_to(ROOT)}: table is empty")
        return []
    header = tuple(raw_rows[0])
    if header != expected_header:
        errors.append(
            f"{path.relative_to(ROOT)}: header {header!r} does not match "
            f"required schema {expected_header!r}"
        )
        return []
    rows: list[dict[str, str]] = []
    for line_number, values in enumerate(raw_rows[1:], start=2):
        if len(values) != len(expected_header):
            errors.append(
                f"{path.relative_to(ROOT)}:{line_number}: expected "
                f"{len(expected_header)} columns, found {len(values)}"
            )
            continue
        row = dict(zip(expected_header, values, strict=True))
        row["_line_number"] = str(line_number)
        rows.append(row)
    return rows


def _candidate_occurrence_count(
    text: str,
    zh: str,
    *,
    method: str,
    excluded_suffixes: Sequence[str] = (),
) -> int:
    if method == "literal-substring":
        return text.count(zh)
    if method != "literal-substring-excluding-immediate-suffix":
        raise PipelineError(f"Unsupported termbase count method: {method!r}")
    count = 0
    cursor = 0
    while True:
        index = text.find(zh, cursor)
        if index < 0:
            return count
        end = index + len(zh)
        if not any(text.startswith(suffix, end) for suffix in excluded_suffixes):
            count += 1
        cursor = end


def validate_termbase(
    config: dict[str, Any],
    corpus: Corpus,
    diplomatic_text: str,
    diplomatic_lines: Sequence[str],
    critical_records: Sequence[LineRecord],
    *,
    termbase_dir: Path = TERMBASE_DIR,
) -> dict[str, Any]:
    """Validate termbase ownership, references, provenance, and corpus evidence."""
    errors: list[str] = []
    warnings: list[str] = []
    tables = {
        name: _load_termbase_table(termbase_dir, name, errors)
        for name in TERMBASE_TABLE_SCHEMAS
    }
    relative_manifest = (
        TERMBASE_MANIFEST_PATH.relative_to(ROOT)
        if termbase_dir == TERMBASE_DIR
        else Path("corpus-manifest.json")
    )
    manifest_path = termbase_dir / "corpus-manifest.json"
    try:
        manifest = load_json(manifest_path)
    except PipelineError as exc:
        errors.append(str(exc))
        manifest = {}

    expected_manifest_keys = {
        "schema_version",
        "count_basis",
        "candidate_count_rules",
    }
    if manifest and set(manifest) != expected_manifest_keys:
        errors.append(
            f"{relative_manifest}: root keys must be exactly "
            f"{sorted(expected_manifest_keys)}"
        )
    if manifest.get("schema_version") != 1:
        errors.append(f"{relative_manifest}: schema_version must be 1")
    count_basis = manifest.get("count_basis", {})
    expected_basis_keys = {
        "role",
        "source_path",
        "sha256",
        "unit",
        "default_method",
        "default_scope",
    }
    if not isinstance(count_basis, dict) or set(count_basis) != expected_basis_keys:
        errors.append(
            f"{relative_manifest}: count_basis keys must be exactly "
            f"{sorted(expected_basis_keys)}"
        )
        count_basis = {}
    if count_basis.get("role") != "immutable-diplomatic-baseline":
        errors.append(
            f"{relative_manifest}: count_basis.role must be "
            "'immutable-diplomatic-baseline'"
        )
    if count_basis.get("source_path") != config["source_path"]:
        errors.append(
            f"{relative_manifest}: count_basis.source_path must match project.json"
        )
    configured_sha = config["expected_source"]["sha256"].upper()
    manifest_sha = str(count_basis.get("sha256", "")).upper()
    if manifest_sha != configured_sha:
        errors.append(
            f"{relative_manifest}: count-basis SHA {manifest_sha!r} does not match "
            f"the locked source SHA {configured_sha}"
        )
    source_path = ROOT / config["source_path"]
    actual_sha = sha256_bytes(source_path.read_bytes()) if source_path.exists() else ""
    if manifest_sha and actual_sha != manifest_sha:
        errors.append(
            f"{relative_manifest}: count-basis SHA does not match current immutable "
            f"baseline bytes ({actual_sha})"
        )
    if count_basis.get("unit") != "non-overlapping Unicode substring occurrences":
        errors.append(f"{relative_manifest}: unsupported count_basis.unit")
    if count_basis.get("default_method") != "literal-substring":
        errors.append(f"{relative_manifest}: unsupported default count method")
    if count_basis.get("default_scope") != "whole-corpus":
        errors.append(f"{relative_manifest}: unsupported default count scope")

    candidate_rules = manifest.get("candidate_count_rules", {})
    if not isinstance(candidate_rules, dict):
        errors.append(f"{relative_manifest}: candidate_count_rules must be an object")
        candidate_rules = {}
    for candidate_id, rule in candidate_rules.items():
        prefix = f"{relative_manifest}: candidate_count_rules.{candidate_id}"
        if not isinstance(rule, dict):
            errors.append(f"{prefix} must be an object")
            continue
        allowed_rule_keys = {"method", "scope", "excluded_suffixes"}
        if not set(rule).issubset(allowed_rule_keys) or not {"method", "scope"}.issubset(rule):
            errors.append(
                f"{prefix} must contain method/scope and only supported keys"
            )
        if rule.get("method") not in {
            "literal-substring",
            "literal-substring-excluding-immediate-suffix",
        }:
            errors.append(f"{prefix}.method is unsupported")
        if rule.get("scope") not in {"whole-corpus", "from-first-source-line"}:
            errors.append(f"{prefix}.scope is unsupported")
        suffixes = rule.get("excluded_suffixes", [])
        if rule.get("method") == "literal-substring-excluding-immediate-suffix":
            if not isinstance(suffixes, list) or not suffixes or not all(
                isinstance(value, str) and value for value in suffixes
            ):
                errors.append(f"{prefix}.excluded_suffixes must be non-empty strings")
        elif "excluded_suffixes" in rule:
            errors.append(f"{prefix}.excluded_suffixes is only valid for suffix exclusion")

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
    validate_unique_id(
        "candidates",
        tables["candidates"],
        "candidate_id",
        r"[A-Z]+-\d{4}",
    )
    validate_unique_id(
        "candidate-links",
        tables["candidate-links"],
        "candidate_link_id",
        r"CLINK-\d{4}",
    )

    entity_by_id = {row["entity_id"]: row for row in tables["entities"]}
    term_by_id = {row["term_id"]: row for row in tables["terms"]}
    canonical_by_id: dict[str, tuple[str, dict[str, str]]] = {
        **{identifier: ("entity", row) for identifier, row in entity_by_id.items()},
        **{identifier: ("term", row) for identifier, row in term_by_id.items()},
    }
    candidate_by_id = {
        row["candidate_id"]: row for row in tables["candidates"]
    }

    canonical_owner_by_zh: dict[str, str] = {}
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
            owner = canonical_owner_by_zh.get(zh)
            if owner and owner != row[id_field]:
                errors.append(
                    f"{prefix}: canonical Chinese {zh!r} is already owned by {owner}"
                )
            else:
                canonical_owner_by_zh[zh] = row[id_field]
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
            unit_text = "\n".join(
                diplomatic_lines[unit.source_line_start - 1 : unit.source_line_end]
            )
            if zh not in unit_text:
                errors.append(
                    f"{prefix}: {zh!r} does not occur in recorded first unit {unit_id}"
                )

    alias_owner_by_zh: dict[str, set[str]] = defaultdict(set)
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
        alias_owner_by_zh[row["zh_alias"]].add(row["entity_id"])
        canonical_owner = canonical_owner_by_zh.get(row["zh_alias"])
        if canonical_owner and canonical_owner != row["entity_id"]:
            errors.append(
                f"{prefix}: alias Chinese is canonically owned by {canonical_owner}"
            )
        for field_name in ("valid_from_unit", "valid_to_unit"):
            unit_id = row[field_name]
            if unit_id and unit_id not in unit_by_id:
                errors.append(f"{prefix}: unknown {field_name} {unit_id!r}")
        first_unit = unit_by_id.get(row["valid_from_unit"])
        if first_unit is not None:
            first_unit_text = "\n".join(
                diplomatic_lines[
                    first_unit.source_line_start - 1 : first_unit.source_line_end
                ]
            )
            if row["zh_alias"] not in first_unit_text:
                errors.append(
                    f"{prefix}: alias {row['zh_alias']!r} does not occur in "
                    f"valid_from_unit {row['valid_from_unit']}"
                )
        if (
            row["valid_from_unit"] in unit_ordinal
            and row["valid_to_unit"] in unit_ordinal
            and unit_ordinal[row["valid_to_unit"]] < unit_ordinal[row["valid_from_unit"]]
        ):
            errors.append(f"{prefix}: valid_to_unit precedes valid_from_unit")

    term_variant_owner_by_zh: dict[str, set[str]] = defaultdict(set)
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
        term_variant_owner_by_zh[row["zh_variant"]].add(row["term_id"])
        canonical_owner = canonical_owner_by_zh.get(row["zh_variant"])
        if canonical_owner and canonical_owner != row["term_id"]:
            errors.append(
                f"{prefix}: variant Chinese is canonically owned by {canonical_owner}"
            )
        unit = unit_by_id.get(row["first_source_unit"])
        if unit is None:
            errors.append(
                f"{prefix}: unknown first_source_unit {row['first_source_unit']!r}"
            )
        else:
            unit_text = "\n".join(
                diplomatic_lines[unit.source_line_start - 1 : unit.source_line_end]
            )
            if row["zh_variant"] not in unit_text:
                errors.append(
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

    seen_candidate_zh: dict[str, str] = {}
    for row in tables["candidates"]:
        require_fields(
            "candidates",
            row,
            (
                "candidate_id",
                "zh",
                "record_type",
                "category",
                "corpus_count",
                "first_source_unit",
                "first_source_line",
                "en_working",
                "review_status",
                "evidence_or_risk",
            ),
        )
        prefix = table_prefix("candidates", row)
        if row["record_type"] not in {"entity", "term"}:
            errors.append(f"{prefix}: unsupported record_type {row['record_type']!r}")
        expected_categories = (
            ENTITY_CATEGORIES if row["record_type"] == "entity" else TERM_CATEGORIES
        )
        if row["category"] not in expected_categories:
            errors.append(f"{prefix}: unsupported category {row['category']!r}")
        if row["review_status"] not in CANDIDATE_STATUSES:
            errors.append(f"{prefix}: unsupported review_status {row['review_status']!r}")
        previous = seen_candidate_zh.get(row["zh"])
        if previous:
            errors.append(
                f"{prefix}: duplicate candidate Chinese {row['zh']!r}; first at {previous}"
            )
        else:
            seen_candidate_zh[row["zh"]] = prefix
        try:
            count_value = int(row["corpus_count"])
            if count_value < 1:
                raise ValueError
        except ValueError:
            errors.append(f"{prefix}: corpus_count must be a positive integer")
        try:
            first_line = int(row["first_source_line"])
            if first_line < 1 or first_line > len(diplomatic_lines):
                raise ValueError
        except ValueError:
            errors.append(f"{prefix}: first_source_line must be a valid source line")
            first_line = 0
        unit = unit_by_id.get(row["first_source_unit"])
        if unit is None:
            errors.append(
                f"{prefix}: unknown first_source_unit {row['first_source_unit']!r}"
            )
        elif first_line and not (
            unit.source_line_start <= first_line <= unit.source_line_end
        ):
            errors.append(
                f"{prefix}: first_source_line {first_line} falls outside "
                f"{row['first_source_unit']} ({unit.source_line_start}-{unit.source_line_end})"
            )
        if first_line and row["zh"] not in diplomatic_lines[first_line - 1]:
            errors.append(
                f"{prefix}: {row['zh']!r} does not occur on first_source_line {first_line}"
            )

    unknown_rule_ids = sorted(set(candidate_rules) - set(candidate_by_id))
    for candidate_id in unknown_rule_ids:
        errors.append(
            f"{relative_manifest}: count rule refers to unknown candidate {candidate_id}"
        )

    links_by_candidate: dict[str, dict[str, str]] = {}
    for row in tables["candidate-links"]:
        require_fields(
            "candidate-links",
            row,
            (
                "candidate_link_id",
                "candidate_id",
                "canonical_id",
                "relation_type",
                "status",
                "notes",
            ),
        )
        prefix = table_prefix("candidate-links", row)
        if row["candidate_id"] not in candidate_by_id:
            errors.append(f"{prefix}: unknown candidate_id {row['candidate_id']!r}")
        if row["canonical_id"] not in canonical_by_id:
            errors.append(f"{prefix}: unknown canonical_id {row['canonical_id']!r}")
        if row["relation_type"] != "promoted-to":
            errors.append(f"{prefix}: relation_type must be 'promoted-to'")
        if row["status"] != "active":
            errors.append(f"{prefix}: status must be 'active'")
        if row["candidate_id"] in links_by_candidate:
            errors.append(
                f"{prefix}: candidate {row['candidate_id']} has multiple canonical links"
            )
        else:
            links_by_candidate[row["candidate_id"]] = row

    for candidate_id, row in candidate_by_id.items():
        prefix = table_prefix("candidates", row)
        link = links_by_candidate.get(candidate_id)
        if row["review_status"] == "promoted" and link is None:
            errors.append(f"{prefix}: promoted candidate lacks a canonical link")
            continue
        if row["review_status"] != "promoted" and link is not None:
            errors.append(f"{prefix}: unpromoted candidate has a canonical link")
        exact_owner = canonical_owner_by_zh.get(row["zh"])
        if exact_owner and row["review_status"] != "promoted":
            errors.append(
                f"{prefix}: canonical-owned Chinese must be promoted and linked to {exact_owner}"
            )
        if link is None or link["canonical_id"] not in canonical_by_id:
            continue
        canonical_kind, canonical_row = canonical_by_id[link["canonical_id"]]
        if canonical_kind != row["record_type"]:
            errors.append(
                f"{prefix}: candidate record_type does not match {link['canonical_id']}"
            )
        possible_owners: set[str] = set()
        if exact_owner:
            possible_owners.add(exact_owner)
        possible_owners.update(alias_owner_by_zh.get(row["zh"], set()))
        possible_owners.update(term_variant_owner_by_zh.get(row["zh"], set()))
        if link["canonical_id"] not in possible_owners:
            errors.append(
                f"{prefix}: Chinese {row['zh']!r} is not owned by linked canonical "
                f"{link['canonical_id']} or one of its registered variants"
            )
        if row["en_working"] != canonical_row["en_preferred"]:
            errors.append(
                f"{prefix}: promoted English {row['en_working']!r} differs from "
                f"{link['canonical_id']} preferred form {canonical_row['en_preferred']!r}"
            )

    critical_text = "\r\n".join(record.text for record in critical_records) + "\r\n"
    count_audit: list[dict[str, Any]] = []
    baseline_mismatches: list[dict[str, Any]] = []
    critical_differences: list[dict[str, Any]] = []
    for row in tables["candidates"]:
        candidate_id = row["candidate_id"]
        rule = candidate_rules.get(candidate_id, {})
        method = rule.get("method", count_basis.get("default_method", "literal-substring"))
        scope = rule.get("scope", count_basis.get("default_scope", "whole-corpus"))
        suffixes = tuple(rule.get("excluded_suffixes", ()))
        try:
            first_line = int(row["first_source_line"])
            recorded_count = int(row["corpus_count"])
        except ValueError:
            continue
        if scope == "from-first-source-line":
            diplomatic_count_text = "\n".join(diplomatic_lines[first_line - 1 :])
            critical_count_text = "\n".join(
                record.text
                for record in critical_records
                if record.source_line >= first_line
            )
        else:
            diplomatic_count_text = diplomatic_text
            critical_count_text = critical_text
        try:
            audited_count = _candidate_occurrence_count(
                diplomatic_count_text,
                row["zh"],
                method=method,
                excluded_suffixes=suffixes,
            )
            current_critical_count = _candidate_occurrence_count(
                critical_count_text,
                row["zh"],
                method=method,
                excluded_suffixes=suffixes,
            )
        except PipelineError as exc:
            errors.append(f"{table_prefix('candidates', row)}: {exc}")
            continue
        item = {
            "candidate_id": candidate_id,
            "zh": row["zh"],
            "method": method,
            "scope": scope,
            "recorded_diplomatic_count": recorded_count,
            "audited_diplomatic_count": audited_count,
            "diplomatic_count_matches": recorded_count == audited_count,
            "current_critical_count": current_critical_count,
            "critical_delta_from_diplomatic": current_critical_count - audited_count,
        }
        count_audit.append(item)
        if recorded_count != audited_count:
            baseline_mismatches.append(item)
            errors.append(
                f"{table_prefix('candidates', row)}: corpus_count {recorded_count} "
                f"does not match immutable diplomatic count {audited_count}"
            )
        if current_critical_count != audited_count:
            critical_differences.append(item)

    promoted_count = sum(
        row["review_status"] == "promoted" for row in tables["candidates"]
    )
    report = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "valid": not errors,
        "count_basis": {
            "role": count_basis.get("role"),
            "source_path": count_basis.get("source_path"),
            "manifest_sha256": manifest_sha,
            "actual_sha256": actual_sha,
            "matches_locked_baseline": bool(
                manifest_sha and manifest_sha == actual_sha == configured_sha
            ),
        },
        "critical_text": {
            "sha256": sha256_text(critical_text),
            "count_differences_are_informational": True,
        },
        "tables": {name: {"rows": len(rows)} for name, rows in tables.items()},
        "canonical_owners": len(canonical_by_id),
        "promoted_candidates": promoted_count,
        "candidate_frequency": {
            "total": len(count_audit),
            "diplomatic_counts_matching": len(count_audit) - len(baseline_mismatches),
            "diplomatic_mismatches": baseline_mismatches,
            "critical_differences": critical_differences,
            "audit": count_audit,
        },
        "warnings": warnings,
        "errors": errors,
    }
    return report


def termbase_audit_markdown(report: dict[str, Any]) -> str:
    counts = report["candidate_frequency"]
    lines = [
        "# Termbase audit",
        "",
        f"- Result: **{'PASS' if report['valid'] else 'FAIL'}**",
        f"- Canonical owners: {report['canonical_owners']}",
        f"- Promoted candidates: {report['promoted_candidates']}",
        (
            "- Diplomatic frequency evidence: "
            f"{counts['diplomatic_counts_matching']} / {counts['total']} matched"
        ),
        (
            "- Count basis SHA-256: `"
            f"{report['count_basis']['manifest_sha256']}`"
        ),
        (
            "- Current critical SHA-256: `"
            f"{report['critical_text']['sha256']}`"
        ),
        "",
        "Critical-text count differences are informational. Candidate corpus_count "
        "is locked to the immutable diplomatic baseline and is never rewritten by patches.",
        "",
    ]
    differences = counts["critical_differences"]
    if differences:
        lines.extend(
            [
                "## Current critical-text differences",
                "",
                "| Candidate | Chinese | Diplomatic | Critical | Delta |",
                "|---|---|---:|---:|---:|",
            ]
        )
        for item in differences:
            lines.append(
                f"| {item['candidate_id']} | {item['zh']} | "
                f"{item['audited_diplomatic_count']} | "
                f"{item['current_critical_count']} | "
                f"{item['critical_delta_from_diplomatic']:+d} |"
            )
        lines.append("")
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


def m0_foundation_subject_sha256(audit: dict[str, Any]) -> str:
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
    try:
        with TRANSLATION_VOLUME_PLAN_PATH.open(
            "r", encoding="utf-8", newline=""
        ) as handle:
            volume_plan_rows = list(csv.DictReader(handle, delimiter="\t"))
    except (FileNotFoundError, UnicodeDecodeError, OSError) as exc:
        raise PipelineError("M0 requires a readable translation volume plan") from exc
    volume_plan_contract = [
        {
            key: row.get(key, "")
            for key in (
                "checkpoint_id",
                "volume_id",
                "first_source_unit",
                "last_source_unit",
                "expected_units",
                "expected_paragraphs",
                "delivery_order",
            )
        }
        for row in volume_plan_rows
    ]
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
        "volume_plan_contract_sha256": canonical_payload_sha256(
            volume_plan_contract
        ),
    }
    return canonical_payload_sha256(payload)


def audit_markdown(audit: dict[str, Any]) -> str:
    source = audit["source"]
    critical = audit["critical"]
    structure = audit["structure"]
    patches = audit["patches"]
    duplicate = audit["duplicate_paragraphs"]
    translation_qa = audit.get("translation_qa", {})
    chinese_alignment = audit.get("chinese_alignment", {})
    nomenclature = audit.get("nomenclature", {})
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
          f"- 数据契约：{'有效' if nomenclature.get('valid') else '无效'}；"
          f"登记对象 {nomenclature.get('item_count', 0):,}。",
          f"- N0–N1 中文名词考据："
          f"{'完成' if nomenclature.get('chinese_research_complete') else '未完成'}。",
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


def create_sqlite_index(
    path: Path,
    corpus: Corpus,
    audit: dict[str, Any],
    critical_sha256: str,
    input_fingerprint: str,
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
    receipts = validate_task_receipts()
    if not receipts["valid"]:
        errors.extend(
            f"Codex task receipts: {message}" for message in receipts["errors"]
        )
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
        receipt_stage = {
            "pilot-draft": "M4",
            "draft": "M5",
            "review": "M6",
            "approved": "M6",
        }.get(status, "M6")
        receipt_report = validate_codex_artifact_receipts(
            document,
            receipts,
            stage=receipt_stage,
            scope_id=source_unit_id,
            producer_required=status in {
                "pilot-draft",
                "draft",
                "review",
                "approved",
            },
            review_required=status in {"review", "approved"},
            acceptance_required=status == "approved",
            validate_references=status != "stale",
            subject_sha256=governed_subject_sha256(document),
        )
        errors.extend(
            f"{prefix}: {message}" for message in receipt_report["errors"]
        )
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
                "producer_receipt_present": receipt_report[
                    "producer_receipt_present"
                ],
                "review_receipt_present": receipt_report[
                    "review_receipt_present"
                ],
                "adjudication_receipt_present": receipt_report[
                    "adjudication_receipt_present"
                ],
                "receipt_chain_accepted": receipt_report[
                    "receipt_chain_accepted"
                ],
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
                "producer_receipt_id",
                "review_receipt_id",
                "adjudication_receipt_id",
                "dossier_path",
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
                        for field_name in (
                            "producer_receipt_id",
                            "review_receipt_id",
                            "adjudication_receipt_id",
                            "dossier_path",
                        ):
                            document_value = document.get(field_name)
                            expected_value = (
                                document_value
                                if isinstance(document_value, str)
                                else ""
                            )
                            if row[field_name] != expected_value:
                                errors.append(
                                    f"{status_path.name}:{row_number}: "
                                    f"{field_name} disagrees with translation file"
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
            "producer_receipt_present": False,
            "review_receipt_present": False,
            "adjudication_receipt_present": False,
            "receipt_chain_accepted": False,
            "errors": [],
            "warnings": [],
        }
    errors: list[str] = []
    warnings: list[str] = []
    receipts = validate_task_receipts()
    if not receipts["valid"]:
        errors.extend(
            f"Codex task receipts: {message}" for message in receipts["errors"]
        )
    document = load_json(translation_path)
    allowed_keys = {
        "schema_version",
        "metadata_translation_id",
        "source_metadata_sha256",
        "status",
        "producer_receipt_id",
        "review_receipt_id",
        "adjudication_receipt_id",
        "dossier_path",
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
    receipt_stage = {
        "pilot-draft": "M4",
        "draft": "M5",
        "review": "M6",
        "approved": "M6",
    }.get(status, "M6")
    receipt_report = validate_codex_artifact_receipts(
        document,
        receipts,
        stage=receipt_stage,
        scope_id="META-EN-0001",
        producer_required=status in {
            "pilot-draft",
            "draft",
            "review",
            "approved",
        },
        review_required=status in {"review", "approved"},
        acceptance_required=status == "approved",
        validate_references=status != "stale",
        subject_sha256=governed_subject_sha256(document),
    )
    errors.extend(
        f"metadata.json: {message}" for message in receipt_report["errors"]
    )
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
        "producer_receipt_present": receipt_report["producer_receipt_present"],
        "review_receipt_present": receipt_report["review_receipt_present"],
        "adjudication_receipt_present": receipt_report[
            "adjudication_receipt_present"
        ],
        "receipt_chain_accepted": receipt_report["receipt_chain_accepted"],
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


def _exact_object_keys(
    value: Any, expected_keys: set[str], *, label: str
) -> list[str]:
    if not isinstance(value, dict):
        return [f"{label} must be an object"]
    actual = set(value)
    if actual == expected_keys:
        return []
    missing = sorted(expected_keys - actual)
    extra = sorted(actual - expected_keys)
    return [f"{label} keys mismatch; missing={missing}, extra={extra}"]


def _m1_readable_prose_errors(value: Any, *, label: str) -> list[str]:
    """Reject unmistakable encoding loss in governed literary dossiers."""
    if not isinstance(value, str) or not value.strip():
        return [f"{label} must be non-empty"]
    if (
        "\ufffd" in value
        or "???" in value
        or re.search(r"(?:[\u3400-\u9fff]\?|\?[\u3400-\u9fff])", value)
    ):
        return [f"{label} contains an encoding-loss marker"]
    return []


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
    """Validate all three hash-locked M1 artifacts without judging their prose."""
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
    if producer_receipt.get("input_sha256") != input_manifest_sha256:
        errors.append("producer receipt input_sha256 does not match the current M1 input manifest")

    producer, producer_errors = _read_m1_json_artifact(
        dossier_path, label="M1 producer dossier"
    )
    errors.extend(producer_errors)
    if producer is not None:
        errors.extend(
            _exact_object_keys(
                producer,
                M1_ALIGNMENT_BATCH_DOSSIER_KEYS,
                label="M1 producer dossier",
            )
        )
        expected_root = {
            "schema_version": 1,
            "dossier_type": "m1-alignment-batch",
            "stage": "M1",
            "batch_id": batch["batch_id"],
            "input_manifest_sha256": input_manifest_sha256,
            "subject_sha256": subject_sha256,
        }
        for field_name, expected_value in expected_root.items():
            if producer.get(field_name) != expected_value:
                errors.append(
                    f"M1 producer dossier {field_name} must be {expected_value!r}"
                )
        scope_records = producer.get("scope_records")
        if not isinstance(scope_records, list):
            errors.append("M1 producer dossier scope_records must be a list")
        else:
            expected_scope_ids = list(batch["scope_ids"])
            actual_scope_ids = [
                record.get("scope_id") if isinstance(record, dict) else None
                for record in scope_records
            ]
            if actual_scope_ids != expected_scope_ids:
                errors.append(
                    "M1 producer dossier scope_records must exactly cover the ordered batch"
                )
            evidence = chinese_alignment_scope_evidence(corpus)
            for index, scope_id in enumerate(expected_scope_ids):
                if index >= len(scope_records):
                    break
                record = scope_records[index]
                label = f"M1 producer scope_records[{index}]"
                key_errors = _exact_object_keys(
                    record, M1_ALIGNMENT_SCOPE_RECORD_KEYS, label=label
                )
                errors.extend(key_errors)
                if not isinstance(record, dict):
                    continue
                row = rows_by_scope[scope_id]
                expected_values = {
                    "scope_id": scope_id,
                    "scope_subject_sha256": governed_subject_sha256(
                        row, exclude_status=False
                    ),
                    "source_critical_sha256": row["source_critical_sha256"],
                    "review_status": row["review_status"],
                    "issue_ids": [
                        value.strip()
                        for value in row.get("issue_ids", "").split(";")
                        if value.strip()
                    ],
                    "paragraph_count": evidence[scope_id]["paragraph_count"],
                    "source_line_start": evidence[scope_id]["source_line_start"],
                    "source_line_end": evidence[scope_id]["source_line_end"],
                    "patch_ids": evidence[scope_id]["patch_ids"],
                }
                for field_name, expected_value in expected_values.items():
                    if record.get(field_name) != expected_value:
                        errors.append(
                            f"{label}.{field_name} does not match current ledger/source evidence"
                        )
                checks = record.get("checks")
                errors.extend(
                    _exact_object_keys(
                        checks, M1_ALIGNMENT_CHECK_KEYS, label=f"{label}.checks"
                    )
                )
                if isinstance(checks, dict) and any(
                    checks.get(field_name) is not True
                    for field_name in M1_ALIGNMENT_CHECK_KEYS
                ):
                    errors.append(f"{label}.checks must contain four literal true values")
                for field_name in ("findings", "disposition_rationale"):
                    errors.extend(
                        _m1_readable_prose_errors(
                            record.get(field_name), label=f"{label}.{field_name}"
                        )
                    )
                if not isinstance(record.get("notes"), str):
                    errors.append(f"{label}.notes must be a string")
                elif record.get("notes") != row.get("notes", ""):
                    errors.append(f"{label}.notes does not match the governed ledger row")
                else:
                    errors.extend(
                        _m1_readable_prose_errors(
                            record.get("notes"), label=f"{label}.notes"
                        )
                    )

    review, review_errors = _read_m1_json_artifact(
        review_receipt.get("output_path", ""), label="M1 counter-review artifact"
    )
    errors.extend(review_errors)
    if review is not None:
        errors.extend(
            _exact_object_keys(
                review,
                M1_ALIGNMENT_REVIEW_KEYS,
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
        scope_reviews = review.get("scope_reviews")
        if not isinstance(scope_reviews, list):
            errors.append("M1 counter-review scope_reviews must be a list")
        else:
            expected_scope_ids = list(batch["scope_ids"])
            actual_scope_ids = [
                record.get("scope_id") if isinstance(record, dict) else None
                for record in scope_reviews
            ]
            if actual_scope_ids != expected_scope_ids:
                errors.append(
                    "M1 counter-review scope_reviews must exactly cover the ordered batch"
                )
            for index, scope_id in enumerate(expected_scope_ids):
                if index >= len(scope_reviews):
                    break
                record = scope_reviews[index]
                label = f"M1 counter-review scope_reviews[{index}]"
                errors.extend(
                    _exact_object_keys(
                        record, M1_ALIGNMENT_SCOPE_REVIEW_KEYS, label=label
                    )
                )
                if not isinstance(record, dict):
                    continue
                row = rows_by_scope[scope_id]
                expected_values = {
                    "scope_id": scope_id,
                    "scope_subject_sha256": governed_subject_sha256(
                        row, exclude_status=False
                    ),
                    "recommendation": row["review_status"],
                }
                for field_name, expected_value in expected_values.items():
                    if record.get(field_name) != expected_value:
                        errors.append(
                            f"{label}.{field_name} does not match the governed ledger row"
                        )
                for field_name in ("findings", "rationale"):
                    errors.extend(
                        _m1_readable_prose_errors(
                            record.get(field_name), label=f"{label}.{field_name}"
                        )
                    )

    adjudication, adjudication_errors = _read_m1_json_artifact(
        adjudication_receipt.get("output_path", ""),
        label="M1 adjudication artifact",
    )
    errors.extend(adjudication_errors)
    if adjudication is not None:
        errors.extend(
            _exact_object_keys(
                adjudication,
                M1_ALIGNMENT_ADJUDICATION_KEYS,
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
        scope_adjudications = adjudication.get("scope_adjudications")
        if not isinstance(scope_adjudications, list):
            errors.append("M1 adjudication scope_adjudications must be a list")
        else:
            expected_scope_ids = list(batch["scope_ids"])
            actual_scope_ids = [
                record.get("scope_id") if isinstance(record, dict) else None
                for record in scope_adjudications
            ]
            if actual_scope_ids != expected_scope_ids:
                errors.append(
                    "M1 adjudication scope_adjudications must exactly cover the ordered batch"
                )
            for index, scope_id in enumerate(expected_scope_ids):
                if index >= len(scope_adjudications):
                    break
                record = scope_adjudications[index]
                label = f"M1 adjudication scope_adjudications[{index}]"
                errors.extend(
                    _exact_object_keys(
                        record,
                        M1_ALIGNMENT_SCOPE_ADJUDICATION_KEYS,
                        label=label,
                    )
                )
                if not isinstance(record, dict):
                    continue
                row = rows_by_scope[scope_id]
                expected_values = {
                    "scope_id": scope_id,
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
                errors.extend(
                    _m1_readable_prose_errors(
                        record.get("rationale"), label=f"{label}.rationale"
                    )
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


def _m2_substantive_prose_errors(value: Any, *, label: str) -> list[str]:
    errors = _m1_readable_prose_errors(value, label=label)
    if errors:
        return errors
    assert isinstance(value, str)
    compact = re.sub(r"\s+", "", value)
    if len(compact) < 24:
        errors.append(f"{label} must contain specific substantive prose")
    if re.search(
        r"(?:TODO|TBD|待补|待查|占位|模板|无内容|lorem\s+ipsum)",
        value,
        flags=re.IGNORECASE,
    ):
        errors.append(f"{label} contains placeholder prose")
    return errors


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
            _exact_object_keys(
                producer, M2_N0_PRODUCER_KEYS, label="M2 N0 producer dossier"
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
        records = producer.get("scope_records")
        actual_ids = (
            [record.get("scope_id") if isinstance(record, dict) else None for record in records]
            if isinstance(records, list)
            else []
        )
        if actual_ids != expected_scope_ids:
            errors.append("M2 N0 producer must exactly cover the ordered batch")
        if isinstance(records, list):
            for index, scope_id in enumerate(expected_scope_ids):
                if index >= len(records):
                    break
                record = records[index]
                label = f"M2 N0 producer scope_records[{index}]"
                errors.extend(_exact_object_keys(record, M2_N0_SCOPE_RECORD_KEYS, label=label))
                if not isinstance(record, dict):
                    continue
                row = rows_by_scope[scope_id]
                expected_values = {
                    "scope_id": scope_id,
                    "scope_subject_sha256": governed_subject_sha256(
                        row, exclude_status=False
                    ),
                    "source_critical_sha256": row["source_critical_sha256"],
                    "inventory_status": row["inventory_status"],
                    "item_ids": [
                        value for value in row["item_ids"].split(";") if value
                    ],
                }
                for field_name, expected_value in expected_values.items():
                    if record.get(field_name) != expected_value:
                        errors.append(f"{label}.{field_name} does not match the ledger")
                for field_name in (
                    "recall_routes",
                    "candidate_boundaries",
                    "exclusions",
                    "findings",
                    "rationale",
                ):
                    errors.extend(
                        _m2_substantive_prose_errors(
                            record.get(field_name), label=f"{label}.{field_name}"
                        )
                    )
                if not isinstance(record.get("notes"), str):
                    errors.append(f"{label}.notes must be a string")

    review, artifact_errors = _read_m1_json_artifact(
        review_receipt.get("output_path", ""), label="M2 N0 counter-review"
    )
    errors.extend(artifact_errors)
    if review is not None:
        errors.extend(_exact_object_keys(review, M2_N0_REVIEW_KEYS, label="M2 N0 counter-review"))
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
        records = review.get("scope_reviews")
        actual_ids = (
            [record.get("scope_id") if isinstance(record, dict) else None for record in records]
            if isinstance(records, list)
            else []
        )
        if actual_ids != expected_scope_ids:
            errors.append("M2 N0 review must exactly cover the ordered batch")
        if isinstance(records, list):
            for index, scope_id in enumerate(expected_scope_ids):
                if index >= len(records):
                    break
                record = records[index]
                label = f"M2 N0 review scope_reviews[{index}]"
                errors.extend(_exact_object_keys(record, M2_N0_SCOPE_REVIEW_KEYS, label=label))
                if not isinstance(record, dict):
                    continue
                row = rows_by_scope[scope_id]
                expected_values = {
                    "scope_id": scope_id,
                    "scope_subject_sha256": governed_subject_sha256(row, exclude_status=False),
                    "recommendation": row["inventory_status"],
                }
                for field_name, expected_value in expected_values.items():
                    if record.get(field_name) != expected_value:
                        errors.append(f"{label}.{field_name} does not match the ledger")
                for field_name in (
                    "omission_challenges",
                    "ownership_challenges",
                    "source_question_challenges",
                    "rationale",
                ):
                    errors.extend(_m2_substantive_prose_errors(record.get(field_name), label=f"{label}.{field_name}"))

    adjudication, artifact_errors = _read_m1_json_artifact(
        adjudication_receipt.get("output_path", ""), label="M2 N0 adjudication"
    )
    errors.extend(artifact_errors)
    if adjudication is not None:
        errors.extend(_exact_object_keys(adjudication, M2_N0_ADJUDICATION_KEYS, label="M2 N0 adjudication"))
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
        records = adjudication.get("scope_adjudications")
        actual_ids = (
            [record.get("scope_id") if isinstance(record, dict) else None for record in records]
            if isinstance(records, list)
            else []
        )
        if actual_ids != expected_scope_ids:
            errors.append("M2 N0 adjudication must exactly cover the ordered batch")
        if isinstance(records, list):
            for index, scope_id in enumerate(expected_scope_ids):
                if index >= len(records):
                    break
                record = records[index]
                label = f"M2 N0 adjudication scope_adjudications[{index}]"
                errors.extend(_exact_object_keys(record, M2_N0_SCOPE_ADJUDICATION_KEYS, label=label))
                if not isinstance(record, dict):
                    continue
                row = rows_by_scope[scope_id]
                expected_values = {
                    "scope_id": scope_id,
                    "scope_subject_sha256": governed_subject_sha256(row, exclude_status=False),
                    "disposition": row["inventory_status"],
                }
                for field_name, expected_value in expected_values.items():
                    if record.get(field_name) != expected_value:
                        errors.append(f"{label}.{field_name} does not match the ledger")
                for field_name in ("rationale", "remaining_uncertainty"):
                    errors.extend(_m2_substantive_prose_errors(record.get(field_name), label=f"{label}.{field_name}"))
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
) -> list[dict[str, str]]:
    path = (nomenclature_dir or NOMENCLATURE_DIR) / f"{table_name}.tsv"
    expected_header = NOMENCLATURE_TABLE_SCHEMAS[table_name]
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            raw_rows = list(csv.reader(handle, delimiter="\t"))
    except FileNotFoundError:
        errors.append(f"{path.relative_to(ROOT)}: required table is missing")
        return []
    if not raw_rows:
        errors.append(f"{path.relative_to(ROOT)}: table is empty")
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
            f"{path.relative_to(ROOT)}: header does not match the data contract"
        )
        return []
    rows: list[dict[str, str]] = []
    for line_number, values in enumerate(raw_rows[1:], start=2):
        if len(values) != len(expected_header):
            errors.append(
                f"{path.relative_to(ROOT)}:{line_number}: expected "
                f"{len(expected_header)} columns, found {len(values)}"
            )
            continue
        if any(any(character in value for character in ("\t", "\r", "\n")) for value in values):
            errors.append(
                f"{path.relative_to(ROOT)}:{line_number}: field contains TSV control character"
            )
        row = dict(zip(expected_header, values, strict=True))
        row["_line_number"] = str(line_number)
        rows.append(row)
    return rows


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


def nomenclature_item_subject_sha256(
    item_id: str,
    stage: str,
    *,
    item_owners: dict[str, dict[str, str]],
    tables: dict[str, list[dict[str, str]]],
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
        common_item_fields.append("canonical_owner_id")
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
                    {key: value for key, value in row.items() if key != "_line_number"}
                )
                for row in tables["english-precedents"]
                if row["item_id"] == item_id
            ),
            key=lambda row: row["precedent_id"],
        )
        payload["rendering_candidates"] = sorted(
            (
                governed_subject_payload(
                    {key: value for key, value in row.items() if key != "_line_number"}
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
    return canonical_payload_sha256(payload)


def m2_n1_research_batches(
    item_owners: dict[str, dict[str, str]],
) -> list[dict[str, Any]]:
    active_ids = sorted(
        item_id
        for item_id, item in item_owners.items()
        if item.get("research_status") != "deprecated"
    )
    return [
        {
            "batch_id": f"M2-N1-{index // M2_N1_BATCH_MAX_ITEMS + 1:04d}",
            "item_ids": active_ids[index : index + M2_N1_BATCH_MAX_ITEMS],
        }
        for index in range(0, len(active_ids), M2_N1_BATCH_MAX_ITEMS)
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
            for item_id in item_ids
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
                for item_id in item_ids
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
            "errors": ["M2 N1 batch artifacts cannot resolve the complete receipt chain"],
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
        errors.extend(_exact_object_keys(producer, M2_N1_PRODUCER_KEYS, label="M2 N1 producer dossier"))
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
        records = producer.get("item_records")
        actual_ids = (
            [record.get("item_id") if isinstance(record, dict) else None for record in records]
            if isinstance(records, list)
            else []
        )
        if actual_ids != expected_item_ids:
            errors.append("M2 N1 producer must exactly cover the deterministic item batch")
        if isinstance(records, list):
            for index, item_id in enumerate(expected_item_ids):
                if index >= len(records):
                    break
                record = records[index]
                label = f"M2 N1 producer item_records[{index}]"
                errors.extend(_exact_object_keys(record, M2_N1_ITEM_RECORD_KEYS, label=label))
                if not isinstance(record, dict):
                    continue
                expected_item_hash = nomenclature_item_subject_sha256(
                    item_id, "M2", item_owners=item_owners, tables=tables
                )
                if record.get("item_id") != item_id:
                    errors.append(f"{label}.item_id does not match the batch")
                if record.get("item_subject_sha256") != expected_item_hash:
                    errors.append(f"{label}.item_subject_sha256 has drifted")
                expected_issue_ids = [
                    value
                    for value in item_owners[item_id].get("alignment_issue_ids", "").split(";")
                    if value
                ]
                if record.get("alignment_issue_ids") != expected_issue_ids:
                    errors.append(f"{label}.alignment_issue_ids does not match the item")
                for field_name in (
                    "morphology",
                    "novel_sense",
                    "search_scope",
                    "counterexamples",
                    "uncertainty_confidence",
                ):
                    errors.extend(_m2_substantive_prose_errors(record.get(field_name), label=f"{label}.{field_name}"))
                upstream = record.get("upstream_or_no_source")
                errors.extend(_exact_object_keys(upstream, M2_N1_UPSTREAM_KEYS, label=f"{label}.upstream_or_no_source"))
                if isinstance(upstream, dict):
                    disposition = upstream.get("disposition")
                    if disposition not in M2_N1_UPSTREAM_DISPOSITIONS:
                        errors.append(f"{label}.upstream_or_no_source has invalid disposition")
                    errors.extend(_m2_substantive_prose_errors(upstream.get("rationale"), label=f"{label}.upstream_or_no_source.rationale"))
                    if disposition in {"no-upstream-after-search", "unresolvable-source"}:
                        no_upstream_items.add(item_id)
                    if item_owners[item_id].get("source_status") == "unresolvable-source":
                        if disposition != "unresolvable-source":
                            errors.append(f"{label} must preserve the bounded source uncertainty")
                    elif disposition == "unresolvable-source":
                        errors.append(f"{label} may use unresolvable-source only for a matching item")

    review, artifact_errors = _read_m1_json_artifact(
        review_receipt.get("output_path", ""), label="M2 N1 counter-review"
    )
    errors.extend(artifact_errors)
    if review is not None:
        errors.extend(_exact_object_keys(review, M2_N1_REVIEW_KEYS, label="M2 N1 counter-review"))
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
        records = review.get("item_reviews")
        actual_ids = (
            [record.get("item_id") if isinstance(record, dict) else None for record in records]
            if isinstance(records, list)
            else []
        )
        if actual_ids != expected_item_ids:
            errors.append("M2 N1 review must exactly cover the deterministic item batch")
        if isinstance(records, list):
            for index, item_id in enumerate(expected_item_ids):
                if index >= len(records):
                    break
                record = records[index]
                label = f"M2 N1 review item_reviews[{index}]"
                errors.extend(_exact_object_keys(record, M2_N1_ITEM_REVIEW_KEYS, label=label))
                if not isinstance(record, dict):
                    continue
                expected_hash = nomenclature_item_subject_sha256(
                    item_id, "M2", item_owners=item_owners, tables=tables
                )
                for field_name, expected_value in {
                    "item_id": item_id,
                    "item_subject_sha256": expected_hash,
                    "recommendation": "accepted",
                }.items():
                    if record.get(field_name) != expected_value:
                        errors.append(f"{label}.{field_name} does not match the governed item")
                for field_name in (
                    "morphology_challenge",
                    "novel_sense_challenge",
                    "search_challenge",
                    "upstream_challenge",
                    "counterexample_challenge",
                    "uncertainty_challenge",
                    "rationale",
                ):
                    errors.extend(_m2_substantive_prose_errors(record.get(field_name), label=f"{label}.{field_name}"))

    adjudication, artifact_errors = _read_m1_json_artifact(
        adjudication_receipt.get("output_path", ""), label="M2 N1 adjudication"
    )
    errors.extend(artifact_errors)
    if adjudication is not None:
        errors.extend(_exact_object_keys(adjudication, M2_N1_ADJUDICATION_KEYS, label="M2 N1 adjudication"))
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
        records = adjudication.get("item_adjudications")
        actual_ids = (
            [record.get("item_id") if isinstance(record, dict) else None for record in records]
            if isinstance(records, list)
            else []
        )
        if actual_ids != expected_item_ids:
            errors.append("M2 N1 adjudication must exactly cover the deterministic item batch")
        if isinstance(records, list):
            for index, item_id in enumerate(expected_item_ids):
                if index >= len(records):
                    break
                record = records[index]
                label = f"M2 N1 adjudication item_adjudications[{index}]"
                errors.extend(_exact_object_keys(record, M2_N1_ITEM_ADJUDICATION_KEYS, label=label))
                if not isinstance(record, dict):
                    continue
                expected_hash = nomenclature_item_subject_sha256(
                    item_id, "M2", item_owners=item_owners, tables=tables
                )
                for field_name, expected_value in {
                    "item_id": item_id,
                    "item_subject_sha256": expected_hash,
                    "disposition": "accepted",
                }.items():
                    if record.get(field_name) != expected_value:
                        errors.append(f"{label}.{field_name} does not match the governed item")
                for field_name in ("rationale", "remaining_uncertainty"):
                    errors.extend(_m2_substantive_prose_errors(record.get(field_name), label=f"{label}.{field_name}"))
    return {"errors": errors, "no_upstream_items": no_upstream_items}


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
    errors: list[str] = []
    warnings: list[str] = []
    receipts = validate_task_receipts(receipt_path)
    if not receipts["valid"]:
        errors.extend(
            f"Codex task receipts: {message}" for message in receipts["errors"]
        )

    def is_english_script_form(value: str) -> bool:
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
    manifest = load_json(effective_manifest_path)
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
    if set(manifest) != allowed_manifest_keys:
        errors.append(
            "data/nomenclature/manifest.json: keys mismatch; "
            f"missing={sorted(allowed_manifest_keys - set(manifest))}, "
            f"unknown={sorted(set(manifest) - allowed_manifest_keys)}"
        )
    if manifest.get("schema_version") != 1:
        errors.append("data/nomenclature/manifest.json: schema_version must be 1")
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
    if (
        tables["english-precedents"]
        or tables["rendering-candidates"]
        or early_english_name_analysis
        or early_english_item_status
    ) and not manifest.get("chinese_research_complete"):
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
    dossier_owners = _unique_nomenclature_ids(
        tables["dossiers"],
        table_name="dossiers",
        id_field="dossier_id",
        pattern=r"DOS-[0-9]{6}",
        errors=errors,
    )
    del origin_owners, precedent_owners, rendering_owners, name_analysis_owners

    accepted_chinese_dossiers: Counter[str] = Counter()
    accepted_english_dossiers: Counter[str] = Counter()
    accepted_m2_membership: dict[str, dict[str, str]] = {}
    dossier_no_upstream_items: set[str] = set()
    active_dossier_keys: set[tuple[str, str]] = set()
    m2_rows_by_item: dict[str, dict[str, str]] = {}
    for row in dossier_owners.values():
        prefix = f"data/nomenclature/dossiers.tsv:{row['_line_number']}"
        item_id = row["item_id"]
        stage = row["stage"]
        status = row["status"]
        if item_id not in item_owners:
            errors.append(f"{prefix}: unknown item_id {item_id!r}")
        if stage not in {"M2", "M3"}:
            errors.append(f"{prefix}: stage must be M2 or M3")
        if stage == "M2" and not re.fullmatch(r"M2-N1-[0-9]{4}", row["research_batch_id"]):
            errors.append(f"{prefix}: M2 dossier requires a bounded research_batch_id")
        if stage == "M3" and row["research_batch_id"]:
            errors.append(f"{prefix}: M3 dossier must not reuse the M2 research_batch_id")
        if status not in {"accepted", "rework-required", "unresolved", "superseded"}:
            errors.append(f"{prefix}: invalid dossier status {status!r}")
        if status != "superseded":
            dossier_key = (item_id, stage)
            if dossier_key in active_dossier_keys:
                errors.append(f"{prefix}: duplicate active item/stage dossier")
            active_dossier_keys.add(dossier_key)
        if stage == "M2" and status != "superseded":
            m2_rows_by_item[item_id] = row
        if stage == "M3" and status in {"accepted", "rework-required", "unresolved"}:
            for message in validate_receipt_chain(
                receipts,
                producer_receipt_id=row["producer_receipt_id"].strip(),
                review_receipt_id=row["review_receipt_id"].strip(),
                adjudication_receipt_id=row["adjudication_receipt_id"].strip(),
                stage=stage,
                scope_id=item_id,
                dossier_path=row["dossier_path"].strip(),
                adjudication_status=status,
                subject_sha256=nomenclature_item_subject_sha256(
                    item_id, stage, item_owners=item_owners, tables=tables
                ),
            ):
                errors.append(f"{prefix}: {message}")
        if status == "accepted" and stage == "M3":
            accepted_english_dossiers[item_id] += 1

    for batch in m2_n1_research_batches(item_owners):
        batch_id = batch["batch_id"]
        item_ids = list(batch["item_ids"])
        present = [item_id for item_id in item_ids if item_id in m2_rows_by_item]
        if not present:
            continue
        missing = [item_id for item_id in item_ids if item_id not in m2_rows_by_item]
        if missing:
            errors.append(f"{batch_id}: M2 N1 dossier membership is batch-atomic; missing {missing}")
            continue
        rows_for_batch = [m2_rows_by_item[item_id] for item_id in item_ids]
        if any(row["research_batch_id"] != batch_id for row in rows_for_batch):
            errors.append(f"{batch_id}: research_batch_id does not match deterministic membership")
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
    loaded_seed_tables: dict[str, list[dict[str, str]]] = {}
    if required_seed_forms is None:
        for table_name in (
            "candidates",
            "entities",
            "terms",
            "aliases",
            "term-variants",
        ):
            seed_path = TERMBASE_DIR / f"{table_name}.tsv"
            expected_seed_header = TERMBASE_TABLE_SCHEMAS[table_name]
            try:
                with seed_path.open("r", encoding="utf-8", newline="") as handle:
                    raw_seed_rows = list(csv.reader(handle, delimiter="\t"))
            except FileNotFoundError:
                errors.append(f"{seed_path.relative_to(ROOT)}: seed table is missing")
                loaded_seed_tables[table_name] = []
                continue
            if not raw_seed_rows or tuple(raw_seed_rows[0]) != expected_seed_header:
                errors.append(
                    f"data/termbase/{table_name}.tsv: header does not match the locked census"
                )
                loaded_seed_tables[table_name] = []
                continue
            table_rows: list[dict[str, str]] = []
            for line_number, values in enumerate(raw_seed_rows[1:], start=2):
                if len(values) != len(expected_seed_header):
                    errors.append(
                        f"data/termbase/{table_name}.tsv:{line_number}: malformed census row"
                    )
                    continue
                table_rows.append(dict(zip(expected_seed_header, values, strict=True)))
            loaded_seed_tables[table_name] = table_rows

        def add_seed_obligation(
            obligation_id: str,
            zh_form: str,
            category: str,
            canonical_owner_id: str | None = None,
            allowed_kinds_override: set[str] | None = None,
        ) -> None:
            allowed_kinds = (
                allowed_kinds_override
                or CANDIDATE_CATEGORY_TO_NOMENCLATURE_KINDS.get(category)
            )
            if not allowed_kinds:
                errors.append(
                    f"{obligation_id}: no nomenclature mapping for category {category!r}"
                )
                return
            seed_obligations.append(
                {
                    "obligation_id": obligation_id,
                    "zh_form": zh_form,
                    "allowed_kinds": allowed_kinds,
                    # This is a recall-and-type obligation, not a research-
                    # depth verdict.  A proper name, fictional place or novel
                    # artifact must still be inventoried under the right kind,
                    # but code must not force it into A/B merely because an
                    # earlier census happened to flag it as important.
                    "allowed_depths": {"A", "B", "C", "D"},
                    "canonical_owner_id": canonical_owner_id,
                }
            )

        for row in loaded_seed_tables["candidates"]:
            add_seed_obligation(row["candidate_id"], row["zh"], row["category"])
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
        for row in loaded_seed_tables["entities"]:
            add_seed_obligation(
                f"CANON-{row['entity_id']}",
                row["zh_canonical"],
                row["category"],
                row["entity_id"],
            )
        for row in loaded_seed_tables["terms"]:
            add_seed_obligation(
                f"CANON-{row['term_id']}",
                row["zh"],
                row["category"],
                row["term_id"],
            )
        for row in loaded_seed_tables["aliases"]:
            category = entity_categories.get(row["entity_id"])
            if category is None:
                errors.append(
                    f"{row['alias_id']}: alias owner is absent from the entity census"
                )
            else:
                alias_kinds = {
                    "nickname": {"nickname"},
                    "hypocoristic": {"nickname"},
                    "pseudonym": {"alias"},
                    "title": {"title", "epithet"},
                }.get(row["relation_type"])
                if alias_kinds is None:
                    errors.append(
                        f"{row['alias_id']}: no nomenclature mapping for alias relation {row['relation_type']!r}"
                    )
                else:
                    add_seed_obligation(
                        row["alias_id"],
                        row["zh_alias"],
                        category,
                        row["entity_id"],
                        alias_kinds,
                    )
        for row in loaded_seed_tables["term-variants"]:
            category = term_categories.get(row["term_id"])
            if category is None:
                errors.append(
                    f"{row['term_variant_id']}: variant owner is absent from the term census"
                )
            else:
                add_seed_obligation(
                    row["term_variant_id"],
                    row["zh_variant"],
                    category,
                    row["term_id"],
                )
    else:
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
            for field_name in (
                "claim_text",
                "source_id",
                "locator",
                "evidence_excerpt_or_fact",
                "accessed_at",
                "evidence_receipt_id",
            ):
                if not row[field_name].strip():
                    errors.append(f"{prefix}: supported claim requires {field_name}")
            if row["evidence_receipt_id"].strip():
                membership = accepted_m2_membership.get(row["item_id"])
                expected_batch_id = membership.get("batch_id", "") if membership else ""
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
                    errors.append(f"{prefix}: evidence receipt is not the item's M2 batch producer")
            if row["source_id"] and row["source_id"] not in known_research_sources:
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
                    and row["lineage"] != "uncertain"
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
        if row["status"] in {"reviewed", "approved"}:
            reviewed_name_analyses[row["item_id"]] += 1
            for field_name in (
                "literal_elements",
                "allusion_or_resonance",
                "relationship_scope",
                "disclosure_constraint",
                "review_receipt_id",
            ):
                if not row[field_name].strip():
                    errors.append(
                        f"{prefix}: reviewed name analysis requires {field_name}"
                    )
            if row["review_receipt_id"].strip():
                receipt_stage = "M3" if row["status"] == "approved" else "M2"
                membership = accepted_m2_membership.get(row["item_id"])
                expected_scope_id = (
                    row["item_id"]
                    if receipt_stage == "M3"
                    else (membership.get("batch_id", "") if membership else "")
                )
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
                    receipt_stage == "M2"
                    and membership
                    and row["review_receipt_id"].strip()
                    != membership["review_receipt_id"]
                ):
                    errors.append(f"{prefix}: name review receipt is not the item's M2 batch reviewer")
            if row["structure_type"] in {
                "han-surname-given",
                "compound-surname-given",
            }:
                for field_name in ("surname_zh", "given_name_zh"):
                    if not row[field_name].strip():
                        errors.append(
                            f"{prefix}: surname-given analysis requires {field_name}"
                        )
                if item is not None and (
                    row["surname_zh"] + row["given_name_zh"] != item["zh_form"]
                ):
                    errors.append(
                        f"{prefix}: surname_zh + given_name_zh must equal the item zh_form"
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
            if row["structure_type"] in {
                "han-surname-given",
                "compound-surname-given",
            }:
                if not row["pinyin_form"].strip():
                    errors.append(
                        f"{prefix}: approved surname-given analysis requires pinyin_form"
                    )
                if row["recommended_strategy"] != "pinyin":
                    errors.append(
                        f"{prefix}: confirmed surname-given names require pinyin strategy"
                    )
            final_name_analyses[row["item_id"]] += 1
            final_name_strategy[row["item_id"]] = row["recommended_strategy"]
            final_name_pinyin[row["item_id"]] = row["pinyin_form"]

    precedent_decisions: Counter[str] = Counter()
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
            precedent_decisions[row["item_id"]] += 1
            if item is not None and item["research_status"] not in (
                NOMENCLATURE_ZH_COMPLETE_STATUSES - {"deprecated"}
            ):
                errors.append(
                    f"{prefix}: verified English precedent requires completed Chinese research"
                )
            for field_name in ("english_form", "sense_scope", "source_id", "locator"):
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
            if not professional_source:
                errors.append(
                    f"{prefix}: verified English precedent requires a qualified English-language professional source"
                )
            else:
                qualified_professional_research[row["item_id"]] += 1
            if row["evidence_type"] == "attested":
                if professional_source:
                    attested_professional_precedents[row["item_id"]] += 1
        elif row["status"] == "excluded":
            precedent_decisions[row["item_id"]] += 1
            if not row["risks"].strip() and not row["notes"].strip():
                errors.append(
                    f"{prefix}: excluded precedent decision requires risks or notes"
                )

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
                "semantic_review",
                "ecological_review",
                "phonology_review",
                "morphology_review",
                "false_association_review",
                "register",
                "review_receipt_id",
            ):
                if not row[field_name].strip():
                    errors.append(
                        f"{prefix}: approved rendering requires {field_name}"
                    )
            if row["review_receipt_id"].strip():
                for message in validate_task_receipt_role(
                    receipts,
                    receipt_id=row["review_receipt_id"].strip(),
                    role="counter-reviewer",
                    stage="M3",
                    scope_id=row["item_id"],
                    allowed_statuses={"completed"},
                ):
                    errors.append(f"{prefix}: {message}")
            if row["english_form"].strip() and not is_english_script_form(
                row["english_form"]
            ):
                errors.append(
                    f"{prefix}: approved english_form must use an English-script form with Latin letters and no CJK text"
                )
            item = item_owners.get(row["item_id"])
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
            canonical_promotions[item_id] = promoted
    active_item_by_id = {row["item_id"]: row for row in active_items}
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
    chinese_complete = bool(
        not errors
        and manifest.get("inventory_frozen")
        and manifest.get("chinese_research_complete")
        and chinese_rows_complete
        and not missing_seed_obligations
        and inventory_coverage["complete"]
    )
    english_rows_complete = bool(active_items) and all(
        row["research_status"] == "approved"
        and bool(row["canonical_owner_id"])
        and approved_renderings[row["item_id"]] == 1
        and precedent_decisions[row["item_id"]] >= 1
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
    if manifest.get("inventory_frozen") and not inventory_coverage["complete"]:
        errors.append(
            "nomenclature manifest freezes N0 inventory before whole-corpus scope coverage is complete"
        )
        chinese_complete = False
        english_complete = False
    if manifest.get("english_naming_complete") and not english_rows_complete:
        errors.append(
            "nomenclature manifest declares English naming complete but one or more items lack an approved rendering, a documented precedent disposition, or an accepted M3 Codex dossier"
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
                            in NOMENCLATURE_ZH_COMPLETE_STATUSES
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
                        if row["status"] in {"reviewed", "approved"}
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
    chinese_projection_sha256 = sha256_text(
        json.dumps(
            chinese_projection,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    return {
        "valid": not errors,
        "inventory_frozen": bool(manifest.get("inventory_frozen")),
        "chinese_research_complete": chinese_complete,
        "english_naming_complete": english_complete,
        "english_work_started": bool(
            tables["english-precedents"]
            or tables["rendering-candidates"]
            or early_english_name_analysis
            or early_english_item_status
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
        "canonical_promotion_complete": canonical_promotion_complete,
        "chinese_projection_sha256": chinese_projection_sha256,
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


def nomenclature_markdown(report: dict[str, Any]) -> str:
    return "\n".join(
        [
            "# 名词研究阶段报告",
            "",
            f"数据契约：{'有效' if report['valid'] else '无效'}。",
            f"N0 全量盘点冻结：{'是' if report['inventory_frozen'] else '否'}。",
            f"N0–N1 中文名词考据完成："
            f"{'是' if report['chinese_research_complete'] else '否'}。",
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
    if set(document) != expected_keys:
        errors.append("m2-chinese-nomenclature-snapshot.json keys mismatch")
    if document.get("schema_version") != 1:
        errors.append("M2 snapshot schema_version must be 1")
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
        expected_scope_count = int(
            nomenclature_report.get("inventory_coverage", {}).get("scope_total", 0)
        )
        if document.get("scope_count") != expected_scope_count:
            errors.append("M2 snapshot scope_count differs from the N0 census")
        if document.get("item_count") != nomenclature_report.get("item_count"):
            errors.append("M2 snapshot item_count differs from the N0 inventory")
        if not _is_timezone_aware_iso8601(document.get("captured_at")):
            errors.append("captured M2 snapshot requires timezone-aware captured_at")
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
) -> dict[str, Any]:
    errors: list[str] = []
    receipts = validate_task_receipts()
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
    required_categories = document.get("required_categories")
    if required_categories != list(PILOT_REQUIRED_CATEGORIES):
        errors.append("pilot-approval.json required_categories must match the locked seven-category matrix")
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
    if has_work and not entry_authorized:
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
    for paragraph in corpus.paragraphs:
        paragraphs_by_unit[paragraph.source_unit_id].add(paragraph.paragraph_id)
    seen_sample_ids: set[str] = set()
    approved_categories: set[str] = set()
    seen_target_segment_ids: set[str] = set()
    sample_keys = {
        "sample_id",
        "category",
        "source_unit_id",
        "source_paragraph_ids",
        "source_unit_critical_sha256",
        "target_segments",
        "producer_receipt_id",
        "review_receipt_id",
        "adjudication_receipt_id",
        "dossier_path",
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
        if not isinstance(category, str) or category not in PILOT_REQUIRED_CATEGORIES:
            errors.append(f"{prefix}: invalid category {category!r}")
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
        unknown_source_ids = sorted(
            set(source_ids) - paragraphs_by_unit.get(source_key, set())
        )
        if unknown_source_ids:
            errors.append(f"{prefix}: unknown source_paragraph_ids {unknown_source_ids}")
        target_segments = sample["target_segments"]
        if not isinstance(target_segments, list) or not target_segments:
            errors.append(f"{prefix}: target_segments must be a non-empty array")
            target_segments = []
        covered_source_ids: set[str] = set()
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
            if not isinstance(segment["en"], str) or not segment["en"].strip():
                errors.append(f"{segment_prefix}: English snapshot must be non-empty")
            covered_source_ids.update(segment_source_ids)
        if not set(source_ids).issubset(covered_source_ids):
            errors.append(
                f"{prefix}: target snapshot does not cover every pilot source paragraph"
            )
        if not isinstance(sample["notes"], str):
            errors.append(f"{prefix}: notes must be a string")
        sample_receipt_report = validate_codex_artifact_receipts(
            sample,
            receipts,
            stage="M4",
            scope_id=sample_id if isinstance(sample_id, str) else "",
            producer_required=sample_status in {
                "draft",
                "in-review",
                "approved",
            },
            review_required=sample_status == "approved",
            acceptance_required=sample_status == "approved",
            validate_references=sample_status != "stale",
            subject_sha256=governed_subject_sha256(sample),
        )
        errors.extend(
            f"{prefix}: {message}"
            for message in sample_receipt_report["errors"]
        )
        if (
            sample_status == "approved"
            and category in PILOT_REQUIRED_CATEGORIES
            and sample_receipt_report["receipt_chain_accepted"]
        ):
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
        for field_name, current_hash in current_hashes.items():
            if document.get(field_name) != current_hash:
                errors.append(f"pilot-approval.json {field_name} is stale")
        if approved_categories != set(PILOT_REQUIRED_CATEGORIES):
            errors.append(
                "pilot approval does not contain an approved sample for every required category"
            )
        if not _is_timezone_aware_iso8601(document.get("updated_at")):
            errors.append("approved pilot requires timezone-aware ISO-8601 updated_at")
    return {
        "valid": not errors,
        "status": status,
        "has_work": has_work,
        "complete": bool(status == "approved" and not errors),
        "sample_count": len(samples),
        "approved_categories": sorted(approved_categories),
        "required_categories": list(PILOT_REQUIRED_CATEGORIES),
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
) -> dict[str, Any]:
    errors: list[str] = []
    receipts = validate_task_receipts()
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
    if has_work and not entry_authorized:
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
        if not _is_timezone_aware_iso8601(document.get("updated_at")):
            errors.append("frozen style requires timezone-aware ISO-8601 updated_at")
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
        if milestone["machine_profile"] != expected_machine_profiles[milestone_id]:
            raise PipelineError(f"{prefix}: unsupported machine_profile")
        if milestone["progress_profile"] != expected_progress_profiles[milestone_id]:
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
    header = (
        "checkpoint_id",
        "volume_id",
        "first_source_unit",
        "last_source_unit",
        "expected_units",
        "expected_paragraphs",
        "zh_characters_reference",
        "delivery_order",
    )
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


def translation_snapshot_sha256() -> str:
    paths = [ALIGNMENT_STATUS_PATH, METADATA_TRANSLATION_PATH]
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
            and row.get("producer_receipt_present")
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
            and row.get("receipt_chain_accepted")
            and row.get("title_translated")
        )
        for row in unit_rows
    )
    if quality_profile == "full-draft-v1":
        return {
            "translation_qa_valid": bool(translation_report.get("valid")),
            "translation_issue_ledger_valid": bool(translation_issues.get("valid")),
            "all_source_units_have_complete_drafts": draft_complete
            == len(corpus.units),
            "metadata_draft_complete": bool(
                metadata_report.get("present")
                and metadata_report.get("status") in {"draft", "review", "approved"}
                and metadata_report.get("complete_source_coverage")
                and metadata_report.get("empty_english_segments") == 0
                and metadata_report.get("producer_receipt_present")
            ),
        }
    if quality_profile == "bilingual-approved-v1":
        return {
            "translation_qa_valid": bool(translation_report.get("valid")),
            "all_source_units_approved": approved == len(corpus.units),
            "metadata_approved": bool(
                metadata_report.get("present")
                and metadata_report.get("status") == "approved"
                and metadata_report.get("complete_source_coverage")
                and metadata_report.get("empty_english_segments") == 0
                and metadata_report.get("receipt_chain_accepted")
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
                f"{label} must contain exactly status.tsv, metadata.json, and all "
                f"{len(corpus.units)} source-unit translation files and the target issue ledger"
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
                    replay_translation["metadata"] = replay_metadata
                    replay_translation["valid"] = bool(
                        replay_translation.get("valid") and replay_metadata.get("valid")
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
            if not isinstance(lock, dict) or set(lock) != {"path", "sha256"}:
                raise PipelineError(
                    f"artifact_locks.{decision_name}[{index}] must contain path and sha256"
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
            actual_hash = sha256_bytes(path.read_bytes()) if path.exists() else None
            matches = actual_hash == expected_hash
            group_valid = group_valid and matches
            group_details.append(
                {
                    "path": path_value,
                    "expected_sha256": expected_hash,
                    "actual_sha256": actual_hash,
                    "matches": matches,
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
        if not row["owner"].strip():
            errors.append(f"{prefix}: owner is required")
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
                and row.get("producer_receipt_present")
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
                and row.get("producer_receipt_present")
                and row.get("review_receipt_present")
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
                and row.get("receipt_chain_accepted")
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
                "draft_checkpoint_complete": draft_complete == expected_units,
                "review_checkpoint_complete": review_complete == expected_units,
                "approved_checkpoint_complete": approved == expected_units,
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
) -> dict[str, Any]:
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
        "search_index_verified": audit.get("search_index", {}).get("valid", False),
        "termbase_valid": audit.get("termbase", {}).get("valid", False),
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
    coverage = nomenclature.get("inventory_coverage", {})
    rows["M2"] = _milestone_row(
        definitions["M2"],
        machine_checks={
            "nomenclature_ledger_valid": bool(nomenclature.get("valid")),
            "whole_corpus_inventory_complete": bool(coverage.get("complete")),
            "chinese_research_complete": bool(
                nomenclature.get("chinese_research_complete")
            ),
            "chinese_stage_snapshot_valid": bool(
                audit.get("m2_nomenclature_snapshot", {}).get("valid")
            ),
            "chinese_stage_snapshot_captured": bool(
                audit.get("m2_nomenclature_snapshot", {}).get("complete")
            ),
        },
        progress={
            "current": int(coverage.get("final_scope_count", 0)),
            "total": int(coverage.get("scope_total", 0)),
            "unit": "N0 inventory scopes",
        },
        dependency_rows=rows,
        decisions=decisions,
        artifact_locks=locks,
        has_work=bool(
            coverage.get("reviewed_scope_count", 0)
            or audit.get("m2_nomenclature_snapshot", {}).get("has_work")
        ),
    )
    rows["M3"] = _milestone_row(
        definitions["M3"],
        machine_checks={
            "nomenclature_ledger_valid": bool(nomenclature.get("valid")),
            "english_naming_complete": bool(nomenclature.get("english_naming_complete")),
        },
        progress={
            "current": int(nomenclature.get("approved_renderings", 0)),
            "total": int(nomenclature.get("active_item_count", 0)),
            "unit": "approved English renderings",
        },
        dependency_rows=rows,
        decisions=decisions,
        artifact_locks=locks,
        has_work=bool(nomenclature.get("english_work_started")),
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
                "total": len(PILOT_REQUIRED_CATEGORIES),
                "unit": "approved pilot categories",
            },
            dependency_rows=rows,
            decisions=decisions,
            artifact_locks=locks,
            has_work=bool(pilot_report.get("has_work") or style_report.get("has_work")),
        )
    return {"rows": rows, "decisions": decisions, "artifact_locks": locks}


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
            and metadata.get("receipt_chain_accepted")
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
            "nomenclature", {}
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


def run_build(*, quiet: bool = False) -> tuple[dict[str, Any], Corpus]:
    config = load_config()
    validate_baseline_manifest(config)
    input_fingerprint = build_input_fingerprint(config)
    raw, source_text, original_lines, source_stats = read_and_validate_baseline(config)
    del raw
    records, patch_log = apply_patches(original_lines, config)
    critical_text = "\r\n".join(record.text for record in records) + "\r\n"
    critical_bytes = critical_text.encode("utf-8")
    corpus = segment_corpus(records, original_lines, config)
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
    if not termbase_report["valid"]:
        raise PipelineError(
            "Termbase validation failed: "
            + "; ".join(termbase_report["errors"][:5])
        )
    audit = build_audit(source_stats, critical_bytes, critical_text, corpus, patch_log)
    audit["termbase"] = termbase_report
    task_receipts = validate_task_receipts()
    foundation_subject_sha256 = m0_foundation_subject_sha256(audit)
    audit["task_receipts"] = {
        "valid": bool(task_receipts["valid"]),
        "receipt_count": int(task_receipts["receipt_count"]),
        "accepted_chains": int(task_receipts["accepted_chains"]),
        "m0_project_chain": resolve_accepted_receipt_scope(
            task_receipts,
            stage="M0",
            scope_id="PROJECT",
            subject_sha256=foundation_subject_sha256,
        ),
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
    audit["m2_nomenclature_snapshot"] = validate_m2_nomenclature_snapshot(
        nomenclature_report,
        audit["critical"]["sha256"],
    )
    milestone_contract = validate_milestone_contract()
    volume_plan = validate_translation_volume_plan(corpus)
    if not volume_plan["valid"]:
        raise PipelineError(
            "Translation volume plan validation failed: "
            + "; ".join(volume_plan["errors"][:5])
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
        nomenclature_seed_template(nomenclature_report),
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
    audit["translation_qa"]["valid"] = (
        audit["translation_qa"]["valid"] and metadata_qa["valid"]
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
        nomenclature_markdown(nomenclature_report),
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
        "promoted_candidates": termbase_report["promoted_candidates"],
        "chinese_alignment_valid": chinese_alignment["valid"],
        "chinese_alignment_final_scopes": chinese_alignment["final_scope_count"],
        "chinese_alignment_total_scopes": chinese_alignment["scope_total"],
        "nomenclature_valid": nomenclature_report["valid"],
        "nomenclature_items": nomenclature_report["item_count"],
        "chinese_nomenclature_complete": nomenclature_report[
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
        if not isinstance(scope_records, list) or [
            record.get("scope_id") if isinstance(record, dict) else None
            for record in scope_records
        ] != expected_scope_ids:
            batch_errors.append(
                f"{batch_id}: producer scope_records do not exactly cover the deterministic batch"
            )
            continue
        candidate_batch_rows: dict[str, dict[str, str]] = {}
        malformed_record = False
        for record, scope_id in zip(scope_records, expected_scope_ids, strict=True):
            if not isinstance(record, dict):
                malformed_record = True
                break
            review_status = record.get("review_status")
            issue_ids = record.get("issue_ids")
            notes = record.get("notes")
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
            if not isinstance(notes, str):
                batch_errors.append(f"{batch_id}/{scope_id}: producer notes must be a string")
                malformed_record = True
                break
            scope = scopes_by_id[scope_id]
            candidate_batch_rows[scope_id] = {
                **scope,
                "review_status": review_status,
                "producer_receipt_id": producer_id,
                "review_receipt_id": review_id,
                "adjudication_receipt_id": adjudication_id,
                "dossier_path": dossier_path,
                "updated_at": adjudication_receipt["created_at"],
                "issue_ids": ";".join(issue_ids),
                "notes": notes,
            }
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


def _atomic_replace_file_set(payloads: dict[Path, bytes]) -> None:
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
    for batch in m2_n1_research_batches(item_owners):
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
                batch_errors.append(f"{batch_id}/{item_id}: dossier batch membership drifted")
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
    expected_batches = m2_n1_research_batches(item_owners)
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
                "research are accepted through exact Codex producer, independent "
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
    return {
        "schema_version": 1,
        "status": "captured",
        "source_critical_sha256": critical_sha256,
        "chinese_projection_sha256": nomenclature_report.get(
            "chinese_projection_sha256"
        ),
        "scope_count": int(
            nomenclature_report.get("inventory_coverage", {}).get("scope_total", 0)
        ),
        "item_count": nomenclature_report.get("item_count"),
        "producer_receipt_id": producer_receipt_id,
        "review_receipt_id": review_receipt_id,
        "adjudication_receipt_id": adjudication_receipt_id,
        "dossier_path": dossier_path,
        "captured_at": captured_at,
        "notes": M2_NOMENCLATURE_SNAPSHOT_NOTES,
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
    coverage = nomenclature_report.get("inventory_coverage", {})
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
        if existing.get("status") != "not-started":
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
        if not isinstance(records, list) or [
            record.get("scope_id") if isinstance(record, dict) else None
            for record in records
        ] != scope_ids:
            batch_errors.append(
                f"{batch_id}: producer scope_records do not exactly cover the deterministic batch"
            )
            continue
        rows_by_scope: dict[str, dict[str, str]] = {}
        malformed = False
        for record, scope_id in zip(records, scope_ids, strict=True):
            if not isinstance(record, dict):
                malformed = True
                break
            status = record.get("inventory_status")
            item_ids = record.get("item_ids")
            notes = record.get("notes")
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
            if not isinstance(notes, str):
                batch_errors.append(f"{batch_id}/{scope_id}: notes must be a string")
                malformed = True
                break
            scope = scopes_by_id[scope_id]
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
                "item_ids": ";".join(item_ids),
                "notes": notes,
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
    config = load_config()
    _, _, lines, _ = read_and_validate_baseline(config)
    records, _ = apply_patches(lines, config)
    corpus = segment_corpus(records, lines, config)
    critical_text = "\r\n".join(record.text for record in records) + "\r\n"
    critical_sha256 = sha256_bytes(critical_text.encode("utf-8"))

    table_errors: list[str] = []
    item_rows = _load_nomenclature_table("items", table_errors)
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
    expected_n1 = {batch["batch_id"] for batch in m2_n1_research_batches(item_owners)}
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
    config = load_config()
    _, _, lines, _ = read_and_validate_baseline(config)
    records, _ = apply_patches(lines, config)
    corpus = segment_corpus(records, lines, config)
    critical_text = "\r\n".join(record.text for record in records) + "\r\n"
    critical_sha256 = sha256_bytes(critical_text.encode("utf-8"))
    nomenclature_report = validate_nomenclature(
        corpus, critical_sha256, receipt_path=receipt_path
    )
    coverage = nomenclature_report.get("inventory_coverage", {})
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
            f"{termbase_report['candidate_frequency']['total']} candidates / "
            f"{len(termbase_report['candidate_frequency']['critical_differences'])} "
            "informational critical-count differences"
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
        pilot = validate_pilot_approval(
            doctor_corpus,
            critical_sha256,
            entry_authorized=False,
        )
        style = validate_style_freeze(
            entry_authorized=False,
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
    db_path = ROOT / config["build_dir"] / "corpus.sqlite3"
    if not db_path.exists() or not build_is_fresh(config):
        run_build(quiet=True)
    connection = sqlite3.connect(db_path)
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


def command_translation_qa(_: argparse.Namespace) -> int:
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


def command_nomenclature_qa(_: argparse.Namespace) -> int:
    audit, _ = run_build(quiet=True)
    report = audit["nomenclature"]
    print(
        f"Chinese N0-N1: "
        f"{'COMPLETE' if report['chinese_research_complete'] else 'INCOMPLETE'}; "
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
            and metadata.get("receipt_chain_accepted")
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
    print("Final QA, two-person book-master approval, decision, and artifact locks remain required for M7 acceptance.")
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
        help="candidate TSV (default: data/nomenclature/staging/m2-consolidated-receipts.tsv)",
    )
    m2_receipts_assemble.set_defaults(func=command_m2_receipts_assemble)
    m2_n1_assemble = subparsers.add_parser(
        "m2-n1-assemble",
        help="Transactionally promote all exact accepted M2 N1 batch chains",
    )
    m2_n1_assemble.set_defaults(func=command_m2_n1_assemble)
    m2_snapshot_capture = subparsers.add_parser(
        "m2-snapshot-capture",
        help="Capture the accepted Chinese-only M2 PROJECT snapshot atomically",
    )
    m2_snapshot_capture.set_defaults(func=command_m2_snapshot_capture)
    nomenclature_qa = subparsers.add_parser(
        "nomenclature-qa",
        help="Validate Chinese provenance research and later English naming design",
    )
    nomenclature_qa.set_defaults(func=command_nomenclature_qa)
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
        return int(args.func(args))
    except PipelineError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
