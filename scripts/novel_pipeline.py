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
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Sequence


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "project.json"
GATE_PATH = ROOT / "data" / "editorial" / "gate.json"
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
    "reviewer",
    "editor",
    "updated_at",
    "issue_ids",
    "notes",
)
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
        "reviewer",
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
        "reviewer",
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
        "reviewer",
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
DECISION_REQUIRED_LOCK_PATHS = {
    "local_source_structure_policy_accepted": {
        "data/research/decisions.tsv",
        "data/research/structure-evidence.tsv",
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
    },
    "chinese_nomenclature_research_completed": {
        "data/nomenclature/manifest.json",
        "data/nomenclature/items.tsv",
        "data/nomenclature/forms.tsv",
        "data/nomenclature/chinese-origins.tsv",
        "data/nomenclature/name-analysis.tsv",
        "data/research/sources.tsv",
    },
    "english_naming_system_approved": {
        "data/nomenclature/manifest.json",
        "data/nomenclature/english-precedents.tsv",
        "data/nomenclature/rendering-candidates.tsv",
        "data/nomenclature/name-analysis.tsv",
    },
    "pilot_translation_approved": {
        "data/editorial/pilot-approval.json",
    },
    "style_guide_frozen": {
        "docs/editorial/translation-style-guide.md",
        "docs/editorial/taste-profile.md",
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
    "translator",
    "editor",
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
    "translator",
    "editor",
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


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def build_input_fingerprint(config: dict[str, Any]) -> str:
    """Hash every tracked input that can change a generated report or index."""
    paths = [
        CONFIG_PATH,
        Path(__file__).resolve(),
        ROOT / "schemas" / "translation-unit.schema.json",
        ROOT / "schemas" / "metadata-translation.schema.json",
        ROOT / "schemas" / "chinese-alignment-record.schema.json",
        ROOT / "data" / "source" / "baseline.json",
        ROOT / config["cleaning_log_path"],
        ROOT / config["source_path"],
        ROOT / config["patches_path"],
        ROOT / "data" / "editorial" / "issues.tsv",
        ISSUE_SCOPES_PATH,
        RESEARCH_SOURCES_PATH,
        GATE_PATH,
        ALIGNMENT_STATUS_PATH,
        CHINESE_REVIEW_STATUS_PATH,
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
    gate_document = load_json(GATE_PATH)
    artifact_locks = gate_document.get("artifact_locks", {})
    if isinstance(artifact_locks, dict):
        for locks in artifact_locks.values():
            if isinstance(locks, list):
                for lock in locks:
                    if isinstance(lock, dict) and isinstance(lock.get("path"), str):
                        candidate = Path(lock["path"])
                        if not candidate.is_absolute():
                            paths.append(ROOT / candidate)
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
    patterns = [
        "传飘而出",
        "粘呼呼",
        "一年多年的岁月",
        "被其撕杀",
    ]
    return {pattern: critical_text.count(pattern) for pattern in patterns}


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
          f"{chinese_alignment.get('scope_total', 0):,} 个范围完成双人终审或留疑裁定。",
          f"- 已进入人工流程："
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
          "## 重复与待人工核验",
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
        for string_key in ("translator", "editor", "chapter_title_en", "notes"):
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
        if not isinstance(segments, list):
            errors.append(f"{prefix}: segments must be an array")
            continue

        expected_paragraphs = paragraph_ids_by_unit[source_unit_id]
        covered: set[str] = set()
        target_ids: set[str] = set()
        previous_source_ordinal = -1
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
        if status == "approved" and (
            not str(document.get("translator", "")).strip()
            or not str(document.get("editor", "")).strip()
        ):
            errors.append(f"{prefix}: approved unit requires translator and editor")
        if status == "approved" and document.get("translator") == document.get("editor"):
            errors.append(f"{prefix}: approved unit requires distinct translator and editor")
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
            }
        )

    if status_path.exists():
        with status_path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            required = {
                "source_unit_id",
                "volume_id",
                "declared_chapter",
                "translation_status",
                "source_critical_sha256",
                "translator",
                "editor",
                "updated_at",
                "notes",
            }
            missing_columns = sorted(required - set(reader.fieldnames or []))
            if missing_columns:
                errors.append(
                    f"{status_path.name}: missing columns {missing_columns}"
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
                        if row["translator"] != str(document.get("translator", "")):
                            errors.append(
                                f"{status_path.name}:{row_number}: translator disagrees with translation file"
                            )
                        if row["editor"] != str(document.get("editor", "")):
                            errors.append(
                                f"{status_path.name}:{row_number}: editor disagrees with translation file"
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
) -> dict[str, Any]:
    if not translation_path.exists():
        return {
            "valid": True,
            "present": False,
            "status": None,
            "source_items_covered": 0,
            "source_items_total": len(metadata_source["items"]),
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
        "translator",
        "editor",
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
    for key in ("translator", "editor", "notes"):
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
        elif status in {"review", "approved"} and not segment["en"].strip():
            errors.append(f"{prefix}: reviewed text cannot be empty")
        if "notes" in segment and not isinstance(segment["notes"], str):
            errors.append(f"{prefix}: notes must be a string")
    omitted = set(expected_ids) - covered
    if status in {"review", "approved"} and omitted:
        errors.append(f"metadata.json: {status} metadata omits {len(omitted)} source items")
    elif status in {"pilot-draft", "draft"} and omitted:
        warnings.append(f"metadata.json: partial draft; {len(omitted)} source items remain")
    if status == "approved" and (
        not str(document.get("translator", "")).strip()
        or not str(document.get("editor", "")).strip()
        or document.get("translator") == document.get("editor")
    ):
        errors.append("metadata.json: approved metadata requires distinct translator and editor")
    return {
        "valid": not errors,
        "present": True,
        "status": status,
        "source_items_covered": len(covered),
        "source_items_total": len(expected_ids),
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


def _is_timezone_aware_iso8601(value: str) -> bool:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None


def validate_chinese_alignment(
    corpus: Corpus,
    *,
    status_path: Path = CHINESE_REVIEW_STATUS_PATH,
) -> dict[str, Any]:
    """Validate the coverage ledger for systematic Chinese-source review."""
    errors: list[str] = []
    warnings: list[str] = []
    scopes = chinese_alignment_scopes(corpus)
    expected = {scope["scope_id"]: scope for scope in scopes}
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
        status_counts[status] += 1
        if status != "unreviewed":
            reviewed_count += 1
        if status in CHINESE_REVIEW_FINAL_STATUSES:
            final_count += 1
        source_hash = row.get("source_critical_sha256", "")
        if source_hash and source_hash != scope["source_critical_sha256"]:
            errors.append(f"{prefix}: stale source_critical_sha256")
        if status != "unreviewed":
            if source_hash != scope["source_critical_sha256"]:
                errors.append(f"{prefix}: reviewed row requires the current source hash")
            if not row.get("reviewer", "").strip():
                errors.append(f"{prefix}: reviewed row requires reviewer")
            if not _is_timezone_aware_iso8601(row.get("updated_at", "")):
                errors.append(
                    f"{prefix}: reviewed row requires timezone-aware ISO-8601 updated_at"
                )
        if status == "repaired" and not row.get("issue_ids", "").strip():
            errors.append(f"{prefix}: repaired row requires issue_ids")
        if status in CHINESE_REVIEW_FINAL_STATUSES:
            reviewer = row.get("reviewer", "").strip()
            editor = row.get("editor", "").strip()
            if not editor:
                errors.append(f"{prefix}: final row requires editor")
            elif editor == reviewer:
                errors.append(f"{prefix}: reviewer and editor must be distinct")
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
    complete = not errors and final_count == total
    return {
        "valid": not errors,
        "complete_for_translation": complete,
        "scope_total": total,
        "row_count": len(rows),
        "reviewed_scope_count": reviewed_count,
        "final_scope_count": final_count,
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
            "reviewer": "",
            "editor": "",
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
            f"已进入人工流程：{report['reviewed_scope_count']:,}；"
            f"双人终审或留疑裁定：{report['final_scope_count']:,}。",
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


def _load_nomenclature_table(
    table_name: str,
    errors: list[str],
) -> list[dict[str, str]]:
    path = NOMENCLATURE_DIR / f"{table_name}.tsv"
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
    if tuple(raw_rows[0]) != expected_header:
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


def validate_nomenclature(
    corpus: Corpus,
    critical_sha256: str,
    *,
    required_seed_forms: set[str] | None = None,
) -> dict[str, Any]:
    """Validate Chinese provenance research separately from English naming."""
    errors: list[str] = []
    warnings: list[str] = []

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
    manifest = load_json(NOMENCLATURE_MANIFEST_PATH)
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
        name: _load_nomenclature_table(name, errors)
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
    del origin_owners, precedent_owners, rendering_owners, name_analysis_owners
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
    if required_seed_forms is None:
        loaded_seed_tables: dict[str, list[dict[str, str]]] = {}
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
                    "allowed_depths": {"A", "B"},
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
    source_path = RESEARCH_SOURCES_PATH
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
                        {"classical-text", "critical-edition"},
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
        if row["source_status"] not in {"clean", "source-question", "resolved"}:
            errors.append(f"{prefix}: invalid source_status {row['source_status']!r}")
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
        if row["source_status"] not in {"clean", "source-question", "resolved"}:
            errors.append(
                f"{prefix}: invalid source_status {row['source_status']!r}"
            )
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
                "reviewer",
            ):
                if not row[field_name].strip():
                    errors.append(f"{prefix}: supported claim requires {field_name}")
            if row["source_id"] and row["source_id"] not in known_research_sources:
                errors.append(
                    f"{prefix}: unknown source_id {row['source_id']!r}"
                )
            source_metadata = research_source_metadata.get(row["source_id"])
            if source_metadata is not None:
                if (
                    row["claim_type"] in {"form", "novel-sense", "authorial-formation"}
                    and source_metadata["tier"] == "project-authority"
                    and source_metadata["source_kind"] == "local-corpus"
                ):
                    supported_novel_usage[row["item_id"]] += 1
                if (
                    row["claim_type"]
                    in {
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
                "reviewer",
            ):
                if not row[field_name].strip():
                    errors.append(
                        f"{prefix}: reviewed name analysis requires {field_name}"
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
    for row in tables["rendering-candidates"]:
        prefix = f"data/nomenclature/rendering-candidates.tsv:{row['_line_number']}"
        if row["strategy"] not in NOMENCLATURE_RENDERING_STRATEGIES:
            errors.append(f"{prefix}: invalid strategy {row['strategy']!r}")
        if row["status"] == "approved":
            approved_renderings[row["item_id"]] += 1
            for field_name in (
                "english_form",
                "semantic_review",
                "ecological_review",
                "phonology_review",
                "morphology_review",
                "false_association_review",
                "register",
                "reviewer",
            ):
                if not row[field_name].strip():
                    errors.append(
                        f"{prefix}: approved rendering requires {field_name}"
                    )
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
    active_item_by_id = {row["item_id"]: row for row in active_items}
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
            and supported_origins[row["item_id"]] >= 1
            and supported_novel_usage[row["item_id"]] >= 1
            and (
                row["depth"] not in {"A", "B"}
                or supported_upstream_origins[row["item_id"]] >= 1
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
    )
    english_rows_complete = bool(active_items) and all(
        row["research_status"] == "approved"
        and approved_renderings[row["item_id"]] == 1
        and precedent_decisions[row["item_id"]] >= 1
        and (
            row["depth"] == "D"
            or qualified_professional_research[row["item_id"]] >= 1
        )
        for row in active_items
    )
    english_complete = bool(
        chinese_complete
        and manifest.get("english_naming_complete")
        and english_rows_complete
    )
    if manifest.get("chinese_research_complete") and not chinese_rows_complete:
        errors.append(
            "nomenclature manifest declares Chinese research complete but item evidence is incomplete"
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
    if manifest.get("english_naming_complete") and not english_rows_complete:
        errors.append(
            "nomenclature manifest declares English naming complete but approvals are incomplete"
        )
        english_complete = False
    if not item_owners:
        warnings.append("N0 nomenclature inventory has not started")
    return {
        "valid": not errors,
        "inventory_frozen": bool(manifest.get("inventory_frozen")),
        "chinese_research_complete": chinese_complete,
        "english_naming_complete": english_complete,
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
        "qualified_professional_english_records": sum(
            qualified_professional_research.values()
        ),
        "attested_professional_english_forms": sum(
            attested_professional_precedents.values()
        ),
        "known_seed_obligations_total": len(seed_obligations),
        "known_seed_obligations_covered": len(seed_obligations)
        - len(missing_seed_obligations),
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
            "",
            "中文名词考据不以英文候选代替；既有本书英译和小说站材料在所有阶段均排除。",
            "",
        ]
    )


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


def validate_editorial_decisions(gate_document: dict[str, Any]) -> dict[str, bool]:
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


def validate_gate_artifact_locks(
    gate_document: dict[str, Any], decisions: dict[str, bool]
) -> dict[str, Any]:
    lock_groups = gate_document.get("artifact_locks")
    if not isinstance(lock_groups, dict):
        raise PipelineError("gate.json artifact_locks must be an object")
    missing = sorted(set(REQUIRED_EDITORIAL_DECISIONS) - set(lock_groups))
    unknown = sorted(set(lock_groups) - set(REQUIRED_EDITORIAL_DECISIONS))
    if missing or unknown:
        raise PipelineError(
            f"gate.json artifact lock keys mismatch; missing={missing}, unknown={unknown}"
        )
    verified: dict[str, bool] = {}
    details: dict[str, list[dict[str, Any]]] = {}
    for decision_name in REQUIRED_EDITORIAL_DECISIONS:
        locks = lock_groups[decision_name]
        if not isinstance(locks, list):
            raise PipelineError(f"artifact_locks.{decision_name} must be an array")
        if decisions[decision_name] and not locks:
            verified[decision_name] = False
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
                DECISION_REQUIRED_LOCK_PATHS[decision_name] - normalized_seen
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
        details[decision_name] = group_details
    return {"verified": verified, "details": details}


def evaluate_gate(audit: dict[str, Any]) -> dict[str, Any]:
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
        "english_naming_system_complete": audit.get("nomenclature", {}).get(
            "english_naming_complete", False
        ),
        "translation_alignment_valid": audit.get("translation_qa", {}).get(
            "valid", False
        ),
    }
    blockers = [name for name, passed in machine_checks.items() if not passed]
    blockers.extend(name for name, passed in decisions.items() if not passed)
    blockers.extend(
        f"artifact_lock_drift:{name}"
        for name, passed in artifact_locks["verified"].items()
        if decisions[name] and not passed
    )
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "ready_for_full_translation": not blockers,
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
    chinese_alignment = validate_chinese_alignment(corpus)
    audit["chinese_alignment"] = {
        key: value for key, value in chinese_alignment.items() if key != "scopes"
    }
    nomenclature_report = validate_nomenclature(
        corpus,
        audit["critical"]["sha256"],
    )
    audit["nomenclature"] = nomenclature_report
    audit["translation_qa"] = validate_translation_units(corpus)
    metadata_source = build_metadata_source(corpus)
    metadata_qa = validate_metadata_translation(metadata_source)
    audit["translation_qa"]["metadata"] = metadata_qa
    audit["translation_qa"]["valid"] = (
        audit["translation_qa"]["valid"] and metadata_qa["valid"]
    )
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
    write_json(build_dir / "reports" / "source-audit.json", audit)
    write_json(build_dir / "reports" / "termbase-audit.json", termbase_report)
    write_json(
        build_dir / "reports" / "translation-qa.json", audit["translation_qa"]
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
    gate = evaluate_gate(audit)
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
    report_path = ROOT / config["build_dir"] / "reports" / "source-audit.json"
    if build_is_fresh(config):
        audit = load_json(report_path)
    else:
        audit, _ = run_build(quiet=True)
    gate = evaluate_gate(audit)
    write_json(
        ROOT / config["build_dir"] / "reports" / "pretranslation-gate.json",
        gate,
    )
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
    nomenclature_qa = subparsers.add_parser(
        "nomenclature-qa",
        help="Validate Chinese provenance research and later English naming design",
    )
    nomenclature_qa.set_defaults(func=command_nomenclature_qa)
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
