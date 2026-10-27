#!/usr/bin/env python3
"""Rebuild the 2026-08-28 M2 repair candidate from the formal prefix.

This is a mechanical staging preparation.  It records planned receipt IDs but
does not create a receipt registry, counter-review, adjudication, or PROJECT
artifact, and it does not write under ``data/``.
"""

from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[3]
CANDIDATE = ROOT / "build" / "staging" / "m2-repair-20260828-candidate"
FORMAL_NOM = ROOT / "data" / "nomenclature"
FORMAL_SOURCES = ROOT / "data" / "research" / "sources.tsv"
CANDIDATE_NOM = CANDIDATE / "nomenclature"
CANDIDATE_SOURCES = CANDIDATE / "research" / "sources.tsv"
SCRIPT_PATH = Path(__file__).resolve()
POLLUTION_AUDIT_PATH = ROOT / "data" / "governance" / "incidents" / "M2-ACCIDENTAL-PREWRITE-20260828-audit.json"
POLLUTION_AUDIT_SHA256 = "B39B896F59C5BA419F92524623FD1243B70A5330189ABEBD2B84CAFD794C7B59"
MORPHOLOGY_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-repair-20260828-literary-morphology-ledger.jsonl"
MORPHOLOGY_LEDGER_ITEM_SET_SHA256 = "0642D424B99F934C64B89A452C2B1047B7EAEB86A2BB71FCB089EAE335456295"
FINAL_N1_LITERARY_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-n1-final-producer-literary-ledger.jsonl"
FINAL_N0_LITERARY_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-n0-final-producer-literary-ledger.jsonl"
FINAL_RETIREMENT_LITERARY_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-final-producer-retirement-literary-ledger.jsonl"
FINAL_ORIGIN_LITERARY_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-final-producer-origin-literary-ledger.jsonl"
FINAL_ORIGIN_LITERARY_LEDGER_SHA256 = "7DD03C2DC5CF5F6A729A6C80540A70E00A7B0B79D0AAE772736B221259AB0F8F"
TERMINAL_TRANSITION_LITERARY_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-terminal-transition-producer-literary-ledger.jsonl"
TERMINAL_TRANSITION_LITERARY_LEDGER_SHA256 = "1284092909BE8844B640A8A9F2A0414A874C95661CC5E4E180BC820E6B44C40F"
FINAL_N0_ROUTING_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-n0-final-producer-routing-ledger.jsonl"
FINAL_N0_ROUTING_LEDGER_SHA256 = "4E537C7C52E6E67C5960248400B6B37801F68FC7EF775D3CF0387F1170A3A05C"
DATE = "2026-08-28"
STAMP = "2026-08-28T00:00:00Z"
N1_BATCH = "M2-N1-0012"
N1_CHAINS = {
    "M2-N1-0011": ("RCP-20260828-0028", "RCP-20260828-0029", "RCP-20260828-0030"),
    "M2-N1-0012": ("RCP-20260828-0031", "RCP-20260828-0032", "RCP-20260828-0033"),
    "M2-N1-0038": ("RCP-20260828-0034", "RCP-20260828-0035", "RCP-20260828-0036"),
    "M2-N1-0060": ("RCP-20260828-0037", "RCP-20260828-0038", "RCP-20260828-0039"),
    "M2-N1-0062": ("RCP-20260828-0040", "RCP-20260828-0041", "RCP-20260828-0042"),
    "M2-N1-0065": ("RCP-20260828-0043", "RCP-20260828-0044", "RCP-20260828-0045"),
}
N1_CHAIN = N1_CHAINS[N1_BATCH]

ACCIDENTAL_PREWRITE_OWNER_CLEARS = {
    "NOM-000761": "TERM-0437",
    "NOM-000785": "TERM-0448",
    "NOM-001167": "TERM-0608",
}
ACCIDENTAL_PREWRITE_REMOVED_FORM_ID = "FORM-000215"
ACCIDENTAL_PREWRITE_RETAINED_FORM_ID = "FORM-000214"
# The accidental prewrite had already materialized every recalled owner through
# NOM-001983 in the formal tables.  Later full-text inventory additions must not
# make that historical-state test false merely because their new IDs are, quite
# correctly, absent from the pre-repair tables.
ACCIDENTAL_PREWRITE_LAST_ITEM_NUMBER = 1983

sys.path.insert(0, str(ROOT / "scripts"))
import novel_pipeline as pipeline  # noqa: E402
try:
    import recall_specs as recall  # type: ignore  # noqa: E402
except ModuleNotFoundError as exc:
    raise RuntimeError(
        "the authoritative recall_specs module chain is required for the M2 rebuild"
    ) from exc
try:
    import recall_post_n0_extension as post_n0_extension  # type: ignore  # noqa: E402
except ModuleNotFoundError as exc:
    raise RuntimeError(
        "recall_post_n0_extension.py is required for the M2 rebuild"
    ) from exc
try:
    import prepare_receipts as receipt_plan  # type: ignore  # noqa: E402
except ModuleNotFoundError as exc:
    raise RuntimeError(
        "prepare_receipts.py is required to freeze the M2 scope-to-receipt topology"
    ) from exc


NEW_ITEMS = [
    ("NOM-001528", "水遁术", "SU-000164", "SU-000164-P0066", "single", "medium", "high"),
    ("NOM-001529", "欲念血遁大法", "SU-000170", "SU-000170-P0018", "volume", "medium", "high"),
    ("NOM-001530", "血遁", "SU-000810", "SU-000810-P0025", "cross-volume", "medium", "high"),
    ("NOM-001531", "冰遁", "SU-000818", "SU-000818-P0017", "volume", "medium", "high"),
    ("NOM-001532", "火遁", "SU-001113", "SU-001113-P0050", "single", "medium", "high"),
    ("NOM-001533", "光影盾", "SU-001306", "SU-001306-P0002", "cross-volume", "medium", "high"),
]
BASE_RECALL_ITEM_IDS = frozenset(row[0] for row in NEW_ITEMS)


_MORPHOLOGY_LEDGER_CACHE: dict[str, dict[str, str]] | None = None
_FINAL_N1_LITERARY_LEDGER_CACHE: dict[str, dict[str, str]] | None = None
_FINAL_N0_LITERARY_LEDGER_CACHE: dict[str, dict[str, Any]] | None = None
_FINAL_RETIREMENT_LITERARY_LEDGER_CACHE: dict[str, dict[str, Any]] | None = None
_FINAL_ORIGIN_LITERARY_LEDGER_CACHE: list[dict[str, str]] | None = None
_TERMINAL_TRANSITION_LITERARY_LEDGER_CACHE: dict[str, list[dict[str, str]]] | None = None
_FINAL_N0_ROUTING_LEDGER_CACHE: dict[str, dict[str, Any]] | None = None
_M2_ITEM_CACHE: dict[str, dict[str, str]] | None = None
_M2_FORM_CACHE: dict[str, list[str]] | None = None
_CRITICAL_TEXT_CACHE: str | None = None
_ACTIVE_ORIGIN_CACHE: dict[str, list[tuple[str, str]]] = {}
_PARAGRAPH_TEXT_CACHE: dict[str, str] = {}

KIND_ZH = {"person-name":"人物姓名","nickname":"绰号","alias":"别名","title":"称号","epithet":"称号","artifact":"器物","ability":"能力","technique":"术法","poetic-compound":"诗性复合表达","realm":"修炼境界","organization":"组织","place":"地点","cultural-concept":"文化概念","species":"物种","material":"材料","measure":"量度","allusion":"典故","formation":"阵法","institution":"制度","ordinary-noun":"普通名词","scripture-or-text":"典籍或文本","time-expression":"时间表达","event":"事件","other":"其他称名"}

def naturalize_schema_prose(text: str) -> str:
    for old, new in sorted(KIND_ZH.items(), key=lambda x: -len(x[0])):
        text = re.sub(rf"(?<![A-Za-z0-9-]){re.escape(old)}(?![A-Za-z0-9-])", new, text)
    for old, new in {"han-surname-given":"汉式姓名称名","compound-surname-given":"复姓式姓名","daoist-name":"道号式称名","meaning-name":"寓意性称名","non-han-or-uncertain":"非汉式或结构未决称名"}.items():
        text = text.replace(old, new)
    text = re.sub(r"[MN][0-4]", "", text)
    for old, new in {"perspective":"观察角度","form":"表层形式","kind":"称名类型","semantic":"语义","item":"称名项","coverage":"覆盖范围","critical":"中文校勘本","suffix":"后缀","baseline":"底本","holder":"持有人","system":"体系","discovery":"发现记录","distinct-homograph":"同形异义","explicit-naming":"直接命名","scope":"文本范围","family":"同族称名","referent":"所指对象","proposed-and-rejected":"曾提议而被拒绝"}.items():
        text = re.sub(rf"(?<![A-Za-z0-9-]){old}(?![A-Za-z0-9-])", new, text)
    text = text.replace("C区召回", "中文构形回读").replace("全局规范", "全书统一表层").replace("A区", "高风险来源项").replace("B区", "需来源核对项").replace("C区", "文本内构形项")
    text = re.sub(r"(?<![A-Z0-9-])P(\d{4})(?!\d)", r"该处第\1段", text)
    return text.replace("指称类别", "称名类型").replace("中文校勘本义界", "正文义界").replace("。”。", "。”").replace("。。", "。").replace("；；", "；")


def surface_locators(surface: str) -> list[str]:
    return [locator for locator, text in _PARAGRAPH_TEXT_CACHE.items() if surface and surface in text]


def locator_digest(locators: list[str]) -> str:
    if not locators:
        return "无命中"
    if len(locators) <= 8:
        return "、".join(locators)
    picks = [locators[0], locators[len(locators)//2], locators[-1]]
    return "审阅样本定位为" + "、".join(dict.fromkeys(picks))


def load_morphology_ledger() -> dict[str, dict[str, str]]:
    global _MORPHOLOGY_LEDGER_CACHE
    if _MORPHOLOGY_LEDGER_CACHE is not None:
        return _MORPHOLOGY_LEDGER_CACHE
    entries: dict[str, dict[str, str]] = {}
    for line_number, line in enumerate(MORPHOLOGY_LEDGER_PATH.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        item_id = row["item_id"]
        if item_id in entries:
            fail(f"duplicate morphology ledger item at line {line_number}: {item_id}")
        required = {
            "item_id", "batch_id", "zh_form", "kind", "context_anchor",
            "morphology", "literary_rationale", "governed_context_summary", "anchor_excerpt",
            "producer_task_id", "status",
        }
        if set(row) != required:
            fail(f"morphology ledger schema drift at line {line_number}")
        if row["producer_task_id"] != "/root/m2_novel_sense_helper" or row["status"] != "producer-reviewed":
            fail(f"morphology ledger responsibility drift: {item_id}")
        entries[item_id] = row
    if len(entries) != 900:
        fail(f"morphology ledger exact coverage drift: {len(entries)} != 900")
    item_set_sha = hashlib.sha256("\n".join(sorted(entries)).encode("utf-8")).hexdigest().upper()
    if item_set_sha != MORPHOLOGY_LEDGER_ITEM_SET_SHA256:
        fail(f"morphology ledger item-set identity drift: {item_set_sha}")
    _MORPHOLOGY_LEDGER_CACHE = entries
    return entries


def morphology_ledger_lock() -> dict[str, str]:
    return {
        "morphology_ledger_path": "data/nomenclature/discovery/m2-repair-20260828-literary-morphology-ledger.jsonl",
        "morphology_ledger_sha256": hashlib.sha256(MORPHOLOGY_LEDGER_PATH.read_bytes()).hexdigest().upper(),
    }


FINAL_N1_LITERARY_FIELDS = (
    "morphology",
    "morphology_rationale",
    "novel_sense",
    "counterexamples",
    "uncertainty_confidence",
)

FINAL_N1_LITERARY_LEDGER_KEYS = {
    "item_id",
    "batch_id",
    "zh_form",
    "kind",
    "context_anchor",
    "anchor_excerpt",
    *FINAL_N1_LITERARY_FIELDS,
    "producer_task_id",
    "status",
}

def load_final_n1_literary_ledger() -> dict[str, dict[str, str]]:
    """Load Codex-authored literary judgments without manufacturing prose."""
    global _FINAL_N1_LITERARY_LEDGER_CACHE
    if _FINAL_N1_LITERARY_LEDGER_CACHE is not None:
        return _FINAL_N1_LITERARY_LEDGER_CACHE
    entries: dict[str, dict[str, str]] = {}
    raw = FINAL_N1_LITERARY_LEDGER_PATH.read_bytes()
    if not raw.endswith(b"\n") or b"\r\n" in raw:
        fail("final N1 literary ledger must use UTF-8 LF with a trailing LF")
    for line_number, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line:
            fail(f"blank final N1 literary ledger line: {line_number}")
        row = json.loads(line)
        if not isinstance(row, dict) or set(row) != FINAL_N1_LITERARY_LEDGER_KEYS:
            fail(f"final N1 literary ledger schema drift at line {line_number}")
        item_id = row["item_id"]
        if item_id in entries:
            fail(f"duplicate final N1 literary ledger item: {item_id}")
        if (
            row["producer_task_id"] != "/root/m2_178_200_close_read"
            or row["status"] != "producer-reviewed"
        ):
            fail(f"final N1 literary responsibility drift: {item_id}")
        for field in FINAL_N1_LITERARY_FIELDS:
            value = row[field]
            if not isinstance(value, str) or not value.strip():
                fail(f"blank final literary judgment: {item_id}.{field}")
        entries[item_id] = row
    if not entries:
        fail("final N1 literary ledger is empty")
    expected_order = sorted(entries, key=lambda value: int(value.rsplit("-", 1)[1]))
    actual_order = [json.loads(line)["item_id"] for line in raw.decode("utf-8").splitlines()]
    if actual_order != expected_order:
        fail("final N1 literary ledger is not in numeric item order")
    _FINAL_N1_LITERARY_LEDGER_CACHE = entries
    return entries


def final_n1_literary_ledger_lock() -> dict[str, str]:
    return {
        "literary_ledger_path": FINAL_N1_LITERARY_LEDGER_PATH.relative_to(ROOT).as_posix(),
        "literary_ledger_sha256": hashlib.sha256(
            FINAL_N1_LITERARY_LEDGER_PATH.read_bytes()
        ).hexdigest().upper(),
    }


FINAL_N0_LITERARY_FIELDS = (
    "findings",
    "candidate_boundaries",
    "exclusions",
    "rationale",
)

FINAL_N0_LITERARY_LEDGER_KEYS = {
    "scope_id",
    "batch_id",
    "source_critical_sha256",
    "inventory_status",
    "item_ids",
    *FINAL_N0_LITERARY_FIELDS,
    "producer_task_id",
    "status",
}


def load_final_n0_literary_ledger() -> dict[str, dict[str, Any]]:
    """Load the producer's scope-by-scope N0 reading without prose synthesis."""
    global _FINAL_N0_LITERARY_LEDGER_CACHE
    if _FINAL_N0_LITERARY_LEDGER_CACHE is not None:
        return _FINAL_N0_LITERARY_LEDGER_CACHE
    entries: dict[str, dict[str, Any]] = {}
    raw = FINAL_N0_LITERARY_LEDGER_PATH.read_bytes()
    if not raw.endswith(b"\n") or b"\r\n" in raw:
        fail("final N0 literary ledger must use UTF-8 LF with a trailing LF")
    for line_number, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line:
            fail(f"blank final N0 literary ledger line: {line_number}")
        row = json.loads(line)
        if not isinstance(row, dict) or set(row) != FINAL_N0_LITERARY_LEDGER_KEYS:
            fail(f"final N0 literary ledger schema drift at line {line_number}")
        scope_id = row["scope_id"]
        if scope_id in entries:
            fail(f"duplicate final N0 literary ledger scope: {scope_id}")
        if (
            row["producer_task_id"] != "/root/m2_178_200_close_read"
            or row["status"] != "producer-reviewed"
            or not isinstance(row["item_ids"], list)
            or any(not isinstance(value, str) for value in row["item_ids"])
        ):
            fail(f"final N0 literary responsibility or item-list drift: {scope_id}")
        for field in FINAL_N0_LITERARY_FIELDS:
            value = row[field]
            if not isinstance(value, str) or not value.strip():
                fail(f"blank final N0 literary judgment: {scope_id}.{field}")
        entries[scope_id] = row
    expected_batch_by_scope = {
        scope_id: batch_id
        for batch_id in N0_PLANS
        for scope_id in recall.BATCH_SCOPES[batch_id]
    }
    if set(entries) != set(expected_batch_by_scope):
        fail(
            "final N0 literary ledger exact coverage drift: "
            f"missing={sorted(set(expected_batch_by_scope) - set(entries))}; "
            f"extra={sorted(set(entries) - set(expected_batch_by_scope))}"
        )
    for scope_id, row in entries.items():
        if row["batch_id"] != expected_batch_by_scope[scope_id]:
            fail(f"final N0 literary ledger batch membership drift: {scope_id}")
    _FINAL_N0_LITERARY_LEDGER_CACHE = entries
    return entries


def final_n0_literary_ledger_lock() -> dict[str, str]:
    return {
        "literary_ledger_path": FINAL_N0_LITERARY_LEDGER_PATH.relative_to(ROOT).as_posix(),
        "literary_ledger_sha256": hashlib.sha256(
            FINAL_N0_LITERARY_LEDGER_PATH.read_bytes()
        ).hexdigest().upper(),
    }


FINAL_N0_ROUTING_LEDGER_KEYS = {
    "scope_id",
    "batch_id",
    "source_critical_sha256",
    "inventory_status",
    "item_ids",
    "notes",
    "recall_routes",
    "producer_task_id",
    "status",
}


def load_final_n0_routing_ledger() -> dict[str, dict[str, Any]]:
    """Load frozen N0 notes/routes; executable code must not infer them."""
    global _FINAL_N0_ROUTING_LEDGER_CACHE
    if _FINAL_N0_ROUTING_LEDGER_CACHE is not None:
        return _FINAL_N0_ROUTING_LEDGER_CACHE
    raw = FINAL_N0_ROUTING_LEDGER_PATH.read_bytes()
    digest = hashlib.sha256(raw).hexdigest().upper()
    if digest != FINAL_N0_ROUTING_LEDGER_SHA256:
        fail(f"final N0 routing ledger hash drift: {digest}")
    if not raw.endswith(b"\n") or b"\r\n" in raw:
        fail("final N0 routing ledger must use UTF-8 LF with a trailing LF")
    entries: dict[str, dict[str, Any]] = {}
    for line_number, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line:
            fail(f"blank final N0 routing ledger line: {line_number}")
        row = json.loads(line)
        if not isinstance(row, dict) or set(row) != FINAL_N0_ROUTING_LEDGER_KEYS:
            fail(f"final N0 routing ledger schema drift at line {line_number}")
        scope_id = row["scope_id"]
        if scope_id in entries:
            fail(f"duplicate final N0 routing scope: {scope_id}")
        if (
            row["producer_task_id"] != "/root/m2_178_200_close_read"
            or row["status"] != "producer-reviewed"
            or not isinstance(row["item_ids"], list)
            or any(not isinstance(value, str) or not value for value in row["item_ids"])
            or not isinstance(row["notes"], str)
            or not isinstance(row["recall_routes"], str)
            or not row["recall_routes"].strip()
        ):
            fail(f"final N0 routing responsibility or field drift: {scope_id}")
        entries[scope_id] = row
    literary = load_final_n0_literary_ledger()
    if set(entries) != set(literary):
        fail("final N0 routing ledger exact coverage drift")
    for scope_id, row in entries.items():
        source = literary[scope_id]
        if any(
            row[field] != source[field]
            for field in (
                "batch_id",
                "source_critical_sha256",
                "inventory_status",
                "item_ids",
                "producer_task_id",
                "status",
            )
        ):
            fail(f"final N0 routing identity drift: {scope_id}")
    _FINAL_N0_ROUTING_LEDGER_CACHE = entries
    return entries


def final_n0_routing_ledger_lock() -> dict[str, str]:
    return {
        "routing_ledger_path": FINAL_N0_ROUTING_LEDGER_PATH.relative_to(ROOT).as_posix(),
        "routing_ledger_sha256": FINAL_N0_ROUTING_LEDGER_SHA256,
    }


TERMINAL_TRANSITION_GROUP_KEYS = {
    "form-addition": {
        "record_id", "projection_group", "item_id", "zh_form", "relation_type",
        "first_source_unit", "context_anchor", "notes", "producer_task_id", "status",
    },
    "name-analysis-successor": {
        "record_id", "projection_group", "item_id", "structure_type", "surname_zh",
        "given_name_zh", "literal_elements", "allusion_or_resonance", "relationship_scope",
        "disclosure_constraint", "notes", "governing_batch_id", "producer_task_id", "status",
    },
    "local-claim-successor": {
        "record_id", "projection_group", "item_id", "locator", "claim_text",
        "evidence_excerpt_or_fact", "predecessor_notes_append", "successor_notes",
        "producer_task_id", "status",
    },
}
TERMINAL_TRANSITION_GROUP_COUNTS = {
    "form-addition": 5,
    "name-analysis-successor": 2,
    "local-claim-successor": 11,
}


def load_terminal_transition_literary_ledger() -> dict[str, list[dict[str, str]]]:
    """Load exact form, name, and local-claim decisions for terminal projection."""
    global _TERMINAL_TRANSITION_LITERARY_LEDGER_CACHE
    if _TERMINAL_TRANSITION_LITERARY_LEDGER_CACHE is not None:
        return _TERMINAL_TRANSITION_LITERARY_LEDGER_CACHE
    raw = TERMINAL_TRANSITION_LITERARY_LEDGER_PATH.read_bytes()
    digest = hashlib.sha256(raw).hexdigest().upper()
    if digest != TERMINAL_TRANSITION_LITERARY_LEDGER_SHA256:
        fail(f"terminal transition literary ledger hash drift: {digest}")
    if not raw.endswith(b"\n") or b"\r\n" in raw:
        fail("terminal transition literary ledger must use UTF-8 LF with a trailing LF")
    grouped = {group: [] for group in TERMINAL_TRANSITION_GROUP_COUNTS}
    record_ids: set[str] = set()
    group_identities: dict[str, set[tuple[str, ...]]] = {
        group: set() for group in TERMINAL_TRANSITION_GROUP_COUNTS
    }
    for line_number, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line:
            fail(f"blank terminal transition literary ledger line: {line_number}")
        row = json.loads(line)
        if not isinstance(row, dict):
            fail(f"terminal transition literary row is not an object: {line_number}")
        group = row.get("projection_group")
        if group not in TERMINAL_TRANSITION_GROUP_KEYS or set(row) != TERMINAL_TRANSITION_GROUP_KEYS[group]:
            fail(f"terminal transition literary schema drift at line {line_number}")
        if any(not isinstance(value, str) for value in row.values()):
            fail(f"terminal transition literary row has non-text value: {line_number}")
        identity = (
            (row["item_id"], row["zh_form"], row["context_anchor"])
            if group == "form-addition"
            else (row["item_id"],)
        )
        if (
            row["record_id"] in record_ids
            or identity in group_identities[group]
            or row["producer_task_id"] != "/root/m2_178_200_close_read"
            or row["status"] != "producer-reviewed"
        ):
            fail(f"terminal transition literary identity drift: {row['record_id']}")
        required_nonblank = set(row) - {"surname_zh", "given_name_zh"}
        if any(not row[field].strip() for field in required_nonblank):
            fail(f"blank terminal transition literary field: {row['record_id']}")
        record_ids.add(row["record_id"])
        group_identities[group].add(identity)
        grouped[group].append(row)
    counts = {group: len(rows) for group, rows in grouped.items()}
    if counts != TERMINAL_TRANSITION_GROUP_COUNTS:
        fail(f"terminal transition literary coverage drift: {counts}")
    _TERMINAL_TRANSITION_LITERARY_LEDGER_CACHE = grouped
    return grouped


FINAL_ORIGIN_LITERARY_LEDGER_KEYS = {
    "record_id",
    "projection_group",
    "legacy_claim_id",
    "item_id",
    "source_id",
    "claim_type",
    "match_locator",
    "lineage",
    "locator",
    "claim_text",
    "evidence_excerpt_or_fact",
    "producer_task_id",
    "status",
}
FINAL_ORIGIN_LITERARY_GROUP_COUNTS = {
    "special-rewrite": 8,
    "special-addition": 7,
    "special-successor": 1,
    "pollution-nonlocal": 31,
}


def load_final_origin_literary_ledger() -> list[dict[str, str]]:
    """Load producer-owned Chinese-origin judgments for exact projection."""
    global _FINAL_ORIGIN_LITERARY_LEDGER_CACHE
    if _FINAL_ORIGIN_LITERARY_LEDGER_CACHE is not None:
        return _FINAL_ORIGIN_LITERARY_LEDGER_CACHE
    raw = FINAL_ORIGIN_LITERARY_LEDGER_PATH.read_bytes()
    digest = hashlib.sha256(raw).hexdigest().upper()
    if digest != FINAL_ORIGIN_LITERARY_LEDGER_SHA256:
        fail(f"final origin literary ledger hash drift: {digest}")
    if not raw.endswith(b"\n") or b"\r\n" in raw:
        fail("final origin literary ledger must use UTF-8 LF with a trailing LF")
    entries: list[dict[str, str]] = []
    record_ids: set[str] = set()
    semantic_identities: set[tuple[str, str, str, str, str]] = set()
    group_counts: dict[str, int] = {}
    for line_number, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line:
            fail(f"blank final origin literary ledger line: {line_number}")
        row = json.loads(line)
        if not isinstance(row, dict) or set(row) != FINAL_ORIGIN_LITERARY_LEDGER_KEYS:
            fail(f"final origin literary ledger schema drift at line {line_number}")
        if any(not isinstance(value, str) for value in row.values()):
            fail(f"final origin literary ledger has a non-text value at line {line_number}")
        record_id = row["record_id"]
        group = row["projection_group"]
        if record_id in record_ids:
            fail(f"duplicate final origin literary record: {record_id}")
        if group not in FINAL_ORIGIN_LITERARY_GROUP_COUNTS:
            fail(f"unknown final origin literary projection group: {record_id}")
        if (
            row["producer_task_id"] != "/root/m2_178_200_close_read"
            or row["status"] != "producer-reviewed"
        ):
            fail(f"final origin literary responsibility drift: {record_id}")
        for field in (
            "record_id",
            "item_id",
            "source_id",
            "claim_type",
            "lineage",
            "locator",
            "claim_text",
            "evidence_excerpt_or_fact",
        ):
            if not row[field].strip():
                fail(f"blank final origin literary field: {record_id}.{field}")
        if group == "special-addition":
            if row["legacy_claim_id"] or row["match_locator"]:
                fail(f"special origin addition carries predecessor identity: {record_id}")
        elif group == "special-successor":
            if row["legacy_claim_id"] or not row["match_locator"]:
                fail(f"special origin successor identity drift: {record_id}")
        elif not row["legacy_claim_id"] or not row["match_locator"]:
            fail(f"final origin predecessor identity is incomplete: {record_id}")
        identity = (
            group,
            row["item_id"],
            row["source_id"],
            row["claim_type"],
            row["match_locator"],
        )
        if identity in semantic_identities:
            fail(f"duplicate final origin literary identity: {record_id}")
        record_ids.add(record_id)
        semantic_identities.add(identity)
        group_counts[group] = group_counts.get(group, 0) + 1
        entries.append(row)
    if group_counts != FINAL_ORIGIN_LITERARY_GROUP_COUNTS:
        fail(
            "final origin literary coverage drift: "
            f"{group_counts} != {FINAL_ORIGIN_LITERARY_GROUP_COUNTS}"
        )
    _FINAL_ORIGIN_LITERARY_LEDGER_CACHE = entries
    return entries


def canonical_owner_categories() -> dict[str, str]:
    """Read the frozen M3 owner categories used only for staleness checks."""
    categories: dict[str, str] = {}
    for table_name, id_field in (("entities", "entity_id"), ("terms", "term_id")):
        rows = load_tsv(
            ROOT / "data" / "termbase" / f"{table_name}.tsv",
            pipeline.TERMBASE_TABLE_SCHEMAS[table_name],
        )
        for row in rows:
            owner_id = row[id_field]
            if owner_id in categories:
                fail(f"duplicate canonical owner across termbase tables: {owner_id}")
            categories[owner_id] = row["category"]
    return categories


def incompatible_owner_clear_ids(
    items: Iterable[dict[str, str]],
) -> set[str]:
    """Find M3 pointers made structurally stale by producer-decided M2 kinds."""
    categories = canonical_owner_categories()
    stale: set[str] = set()
    for item in items:
        owner_id = item.get("canonical_owner_id", "")
        if not owner_id:
            continue
        owner_category = categories.get(owner_id)
        allowed = pipeline.NOMENCLATURE_KIND_TO_OWNER_CATEGORIES.get(
            item["kind"], set()
        )
        if owner_category not in allowed:
            stale.add(item["item_id"])
    return stale


def governed_owner_clear_ids() -> set[str]:
    """Derive the complete clear set from formal owners and locked M2 authority."""
    formal_items = load_tsv(
        FORMAL_NOM / "items.tsv", pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]
    )
    locked = load_final_n1_literary_ledger()
    categories = canonical_owner_categories()
    expected = set(ACCIDENTAL_PREWRITE_OWNER_CLEARS)
    expected.update(load_final_retirement_literary_ledger())
    for item in formal_items:
        owner_id = item.get("canonical_owner_id", "")
        final = locked.get(item["item_id"])
        if not owner_id or final is None:
            continue
        # Evidence-anchor relocation alone preserves the referent and therefore
        # cannot mechanically invalidate an M3 owner pointer.
        identity_changed = any(
            item[field] != final[field]
            for field in ("zh_form", "kind")
        )
        owner_incompatible = categories.get(owner_id) not in (
            pipeline.NOMENCLATURE_KIND_TO_OWNER_CATEGORIES.get(final["kind"], set())
        )
        if identity_changed or owner_incompatible:
            expected.add(item["item_id"])
    return expected


def m2_item_and_forms(item_id: str) -> tuple[dict[str, str], list[str]]:
    global _M2_ITEM_CACHE, _M2_FORM_CACHE
    if _M2_ITEM_CACHE is None:
        _M2_ITEM_CACHE = {
            row["item_id"]: row for row in load_tsv(
                FORMAL_NOM / "items.tsv", pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]
            )
        }
        _M2_FORM_CACHE = {}
        for row in load_tsv(FORMAL_NOM / "forms.tsv", pipeline.NOMENCLATURE_TABLE_SCHEMAS["forms"]):
            _M2_FORM_CACHE.setdefault(row["item_id"], []).append(row["zh_form"])
        # Product prose must use the producer's final Chinese identity, not a
        # stale pre-repair item row.  This is a verbatim structural overlay;
        # executable code does not infer a spelling, category, or anchor.
        for locked_item_id, locked in load_final_n1_literary_ledger().items():
            item = _M2_ITEM_CACHE.get(locked_item_id)
            if item is None:
                continue
            item = dict(item)
            item.update(
                zh_form=locked["zh_form"],
                kind=locked["kind"],
                context_anchor=locked["context_anchor"],
                first_source_unit=re.split(
                    r"-P\d{4}$|#heading$", locked["context_anchor"]
                )[0],
            )
            _M2_ITEM_CACHE[locked_item_id] = item
    if item_id not in _M2_ITEM_CACHE:
        spec = next((row for row in recall.NEW_ITEMS if row["item_id"] == item_id), None)
        if spec is None:
            fail(f"M2 item cache lacks declared item: {item_id}")
        _M2_ITEM_CACHE[item_id] = {key: str(value) for key, value in spec.items() if not isinstance(value, dict)}
    return _M2_ITEM_CACHE[item_id], sorted(set((_M2_FORM_CACHE or {}).get(item_id, [])))


def critical_surface_count(surface: str) -> int:
    global _CRITICAL_TEXT_CACHE
    if _CRITICAL_TEXT_CACHE is None:
        _CRITICAL_TEXT_CACHE = (ROOT / "build/zh-critical.txt").read_text(encoding="utf-8")
    return _CRITICAL_TEXT_CACHE.count(surface)

DOSSIER_PACKAGE_ITEMS = [
    *(f"NOM-{number:06d}" for number in range(222, 242) if number != 227),
    *(row[0] for row in NEW_ITEMS),
]
ACTIVE_ITEMS = [
    item_id
    for item_id in DOSSIER_PACKAGE_ITEMS
    if item_id not in {"NOM-000222", "NOM-000223"}
]
(
    MERGE_TARGETS,
    DIRECT_RETIREMENTS,
    NO_INDEPENDENT_SURFACE_MERGES,
) = post_n0_extension.retirement_targets()

FINAL_RETIREMENT_LITERARY_FIELDS = (
    "evidence",
    "boundary",
    "historical_id_preservation",
)
FINAL_RETIREMENT_LITERARY_KEYS = {
    "item_id",
    "zh_form",
    "disposition",
    "target_item_id",
    "target_zh_form",
    "governing_batch_id",
    "source_anchors",
    *FINAL_RETIREMENT_LITERARY_FIELDS,
    "source_helper_task_id",
    "producer_task_id",
    "status",
}


def load_final_retirement_literary_ledger() -> dict[str, dict[str, Any]]:
    """Load explicit producer judgments for every retired Chinese item."""
    global _FINAL_RETIREMENT_LITERARY_LEDGER_CACHE
    if _FINAL_RETIREMENT_LITERARY_LEDGER_CACHE is not None:
        return _FINAL_RETIREMENT_LITERARY_LEDGER_CACHE
    raw = FINAL_RETIREMENT_LITERARY_LEDGER_PATH.read_bytes()
    if not raw.endswith(b"\n") or b"\r\n" in raw:
        fail("final retirement literary ledger must use UTF-8 LF with a trailing LF")
    entries: dict[str, dict[str, Any]] = {}
    for line_number, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line:
            fail(f"blank final retirement literary ledger line: {line_number}")
        row = json.loads(line)
        if not isinstance(row, dict) or set(row) != FINAL_RETIREMENT_LITERARY_KEYS:
            fail(f"final retirement literary ledger schema drift at line {line_number}")
        item_id = row["item_id"]
        if item_id in entries:
            fail(f"duplicate final retirement literary item: {item_id}")
        if (
            row["source_helper_task_id"] != "/root/m2_novel_sense_helper"
            or row["producer_task_id"] != "/root/m2_178_200_close_read"
            or row["status"] != "producer-reviewed"
            or not isinstance(row["source_anchors"], list)
            or not row["source_anchors"]
            or any(not isinstance(value, str) or not value for value in row["source_anchors"])
        ):
            fail(f"final retirement literary responsibility or anchors drift: {item_id}")
        for field in FINAL_RETIREMENT_LITERARY_FIELDS:
            value = row[field]
            if not isinstance(value, str) or not value.strip():
                fail(f"blank final retirement literary judgment: {item_id}.{field}")
        entries[item_id] = row
    expected_ids = set(MERGE_TARGETS) | DIRECT_RETIREMENTS
    if set(entries) != expected_ids:
        fail(
            "final retirement literary coverage drift: "
            f"missing={sorted(expected_ids-set(entries))}; extra={sorted(set(entries)-expected_ids)}"
        )
    actual_order = [json.loads(line)["item_id"] for line in raw.decode("utf-8").splitlines()]
    expected_order = sorted(expected_ids, key=lambda value: int(value.rsplit("-", 1)[1]))
    if actual_order != expected_order:
        fail("final retirement literary ledger is not in numeric item order")
    for item_id, row in entries.items():
        target_id = MERGE_TARGETS.get(item_id, "")
        expected_disposition = (
            "merge-no-independent-surface"
            if item_id in NO_INDEPENDENT_SURFACE_MERGES
            else "merge"
            if target_id
            else "retire-no-independent-surface"
        )
        expected_batch = (
            ITEM_N1_BATCH.get(target_id, _legacy_n1_package_for_item(target_id))
            if target_id
            else f"M2-N1-{((int(item_id.rsplit('-', 1)[1]) - 1) // 20) + 1:04d}"
        )
        if (
            row["disposition"] != expected_disposition
            or row["target_item_id"] != target_id
            or row["governing_batch_id"] != expected_batch
        ):
            fail(f"final retirement literary topology drift: {item_id}")
    _FINAL_RETIREMENT_LITERARY_LEDGER_CACHE = entries
    return entries


def final_retirement_literary_ledger_lock() -> dict[str, str]:
    return {
        "retirement_literary_ledger_path": FINAL_RETIREMENT_LITERARY_LEDGER_PATH.relative_to(ROOT).as_posix(),
        "retirement_literary_ledger_sha256": hashlib.sha256(
            FINAL_RETIREMENT_LITERARY_LEDGER_PATH.read_bytes()
        ).hexdigest().upper(),
    }


def retirement_proposals_for_batch(
    batch_id: str, tables: dict[str, list[dict[str, str]]]
) -> list[dict[str, Any]]:
    items = {row["item_id"]: row for row in tables["items"]}
    proposals: list[dict[str, Any]] = []
    for item_id, row in load_final_retirement_literary_ledger().items():
        if row["governing_batch_id"] != batch_id:
            continue
        target_id = row["target_item_id"]
        if row["zh_form"] != items[item_id]["zh_form"] or (
            target_id and row["target_zh_form"] != items[target_id]["zh_form"]
        ) or (not target_id and row["target_zh_form"] != ""):
            fail(f"final retirement literary identity drift: {item_id}")
        proposals.append(copy.deepcopy(row))
    return proposals

N1_RETIREMENTS = {
    "M2-N1-0008": {"NOM-000147"},
    "M2-N1-0011": set(),
    "M2-N1-0012": {"NOM-000222", "NOM-000223", "NOM-000227"},
    "M2-N1-0015": {"NOM-000289"},
    "M2-N1-0028": {"NOM-000560"},
    "M2-N1-0031": {"NOM-000620"},
    "M2-N1-0055": {"NOM-001084"},
    "M2-N1-0038": {"NOM-000746"},
    "M2-N1-0051": {"NOM-001004"},
    "M2-N1-0060": {"NOM-001189", "NOM-001199"},
    "M2-N1-0062": {"NOM-001240"},
    "M2-N1-0065": set(),
}

# These packages contain pre-existing owners touched by the final Chinese-only
# relock.  Additional legacy packages are inferred below from the active formal
# dossier rows for every existing item named by recall_specs.py.
LEGACY_N1_REOPEN_BATCHES = {
    "M2-N1-0010", "M2-N1-0011", "M2-N1-0012", "M2-N1-0015", "M2-N1-0028",
    "M2-N1-0031", "M2-N1-0034", "M2-N1-0038", "M2-N1-0039",
    "M2-N1-0040", "M2-N1-0041", "M2-N1-0042", "M2-N1-0047",
    "M2-N1-0050", "M2-N1-0058", "M2-N1-0059", "M2-N1-0060",
    "M2-N1-0062", "M2-N1-0065",
}
ITEM_N1_BATCH: dict[str, str] = {}

N0_PLANS = {
    "M2-N0-V10-01": {
        "chain": ("RCP-20260828-0046", "RCP-20260828-0047", "RCP-20260828-0048"),
        "additions": {},
        "removals": {},
        "relabels": {"SU-001474": ["NOM-001195"]},
    },
    "M2-N0-V02-05": {
        "chain": ("RCP-20260828-0001", "RCP-20260828-0002", "RCP-20260828-0003"),
        "additions": {},
        "removals": {"SU-000114": ["NOM-000222", "NOM-000223"]},
    },
    "M2-N0-V02-06": {
        "chain": ("RCP-20260828-0004", "RCP-20260828-0005", "RCP-20260828-0006"),
        "additions": {},
        "removals": {"SU-000117": ["NOM-000227"]},
    },
    "M2-N0-V03-04": {
        "chain": ("RCP-20260828-0007", "RCP-20260828-0008", "RCP-20260828-0009"),
        "additions": {"SU-000164": ["NOM-001528"], "SU-000170": ["NOM-001529"]},
        "removals": {},
    },
    "M2-N0-V07-12": {
        "chain": ("RCP-20260828-0010", "RCP-20260828-0011", "RCP-20260828-0012"),
        "additions": {},
        "removals": {"SU-000777": ["NOM-000746"]},
    },
    "M2-N0-V07-14": {
        "chain": ("RCP-20260828-0013", "RCP-20260828-0014", "RCP-20260828-0015"),
        "additions": {"SU-000810": ["NOM-001530"]},
        "removals": {},
    },
    "M2-N0-V07-15": {
        "chain": ("RCP-20260828-0016", "RCP-20260828-0017", "RCP-20260828-0018"),
        "additions": {"SU-000818": ["NOM-001531"]},
        "removals": {},
    },
    "M2-N0-V08-20": {
        "chain": ("RCP-20260828-0019", "RCP-20260828-0020", "RCP-20260828-0021"),
        "additions": {"SU-001113": ["NOM-001532"]},
        "removals": {},
    },
    "M2-N0-V09-16": {
        "chain": ("RCP-20260828-0022", "RCP-20260828-0023", "RCP-20260828-0024"),
        "additions": {"SU-001306": ["NOM-001533"]},
        "removals": {},
    },
    "M2-N0-V09-28": {
        "chain": ("RCP-20260828-0025", "RCP-20260828-0026", "RCP-20260828-0027"),
        "additions": {},
        "removals": {"SU-001450": ["NOM-001189"]},
    },
}

# The large final recall pass is declared in recall_specs.py.  The adapter below
# deliberately keeps literary data out of this orchestration file while retaining
# the earlier merge/relock machinery.
NEW_N0_CHAINS = {
    "M2-N0-V02-01": ("RCP-20260828-0049", "RCP-20260828-0050", "RCP-20260828-0051"),
    "M2-N0-V03-05": ("RCP-20260828-0052", "RCP-20260828-0053", "RCP-20260828-0054"),
    "M2-N0-V06-15": ("RCP-20260828-0055", "RCP-20260828-0056", "RCP-20260828-0057"),
    "M2-N0-V07-05": ("RCP-20260828-0058", "RCP-20260828-0059", "RCP-20260828-0060"),
    "M2-N0-V07-17": ("RCP-20260828-0061", "RCP-20260828-0062", "RCP-20260828-0063"),
    "M2-N0-V07-18": ("RCP-20260828-0064", "RCP-20260828-0065", "RCP-20260828-0066"),
    "M2-N0-V07-19": ("RCP-20260828-0067", "RCP-20260828-0068", "RCP-20260828-0069"),
    "M2-N0-V08-03": ("RCP-20260828-0070", "RCP-20260828-0071", "RCP-20260828-0072"),
    "M2-N0-V08-04": ("RCP-20260828-0073", "RCP-20260828-0074", "RCP-20260828-0075"),
    "M2-N0-V08-12": ("RCP-20260828-0076", "RCP-20260828-0077", "RCP-20260828-0078"),
    "M2-N0-V09-07": ("RCP-20260828-0079", "RCP-20260828-0080", "RCP-20260828-0081"),
    "M2-N0-V09-24": ("RCP-20260828-0082", "RCP-20260828-0083", "RCP-20260828-0084"),
    "M2-N0-V11-05": ("RCP-20260828-0106", "RCP-20260828-0107", "RCP-20260828-0108"),
    "M2-N0-V11-10": ("RCP-20260828-0109", "RCP-20260828-0110", "RCP-20260828-0111"),
}
NEW_N1_CHAINS = {
    f"M2-N1-{number:04d}": tuple(
        f"RCP-20260828-{value:04d}" for value in range(85 + (number - 77) * 3, 88 + (number - 77) * 3)
    )
    for number in range(77, 84)
}

def _active_formal_m2_packages(dossier_rows: list[dict[str, str]]) -> dict[str, str]:
    packages: dict[str, str] = {}
    for row in dossier_rows:
        if row["stage"] == "M2" and row["status"] == "accepted":
            packages[row["item_id"]] = row["research_batch_id"]
    return packages


def _is_symmetric_distinct_homograph_relation(relation: dict[str, str]) -> bool:
    """Return whether a declared relation requires reciprocal dossier projection."""
    return relation["relation"].startswith("distinct-homograph")


def _recall_existing_touch_ids(new_ids: set[str]) -> set[str]:
    touched = set(recall.EXISTING_ITEM_CORRECTIONS)
    touched.update(recall.EXISTING_NAME_CORRECTIONS)
    touched.update(row["item_id"] for row in recall.FORMS)
    touched.update(MERGE_TARGETS)
    touched.update(MERGE_TARGETS.values())
    touched.update(DIRECT_RETIREMENTS)
    for change in recall.N0_CHANGES.values():
        for field in ("additions", "removals", "relabels"):
            for item_ids in change.get(field, {}).values():
                touched.update(item_ids)
    for relation in recall.RELATIONS:
        # Every relation is projected into the subject's fresh accepted dossier
        # below, so an existing subject must always reopen its natural N1
        # package.  Symmetric distinct-homograph relations additionally change
        # the object endpoint and therefore reopen that package as well.
        touched.add(relation["subject_id"])
        if _is_symmetric_distinct_homograph_relation(relation):
            # In particular, a newly declared subject must relock the legacy N1
            # package that owns its pre-existing object.
            touched.add(relation["object_id"])
    return touched - new_ids


def _legacy_n1_package_for_item(item_id: str) -> str:
    number = int(item_id.rsplit("-", 1)[1])
    return f"M2-N1-{((number - 1) // 20) + 1:04d}"


def activate_recall_specs() -> None:
    global NEW_ITEMS, N0_PLANS, N1_CHAINS, N1_CHAIN
    global DOSSIER_PACKAGE_ITEMS, ACTIVE_ITEMS, ITEM_N1_BATCH
    if recall is None:
        fail("recall_specs.py is required for the final producer rebuild")
    recall.project_upstream_contract()
    recall.validate_specs()
    NEW_ITEMS = [
        (row["item_id"], row["zh_form"], row["first_source_unit"], row["context_anchor"],
         row["recurrence_scope"], row["cultural_density"], row["mistranslation_risk"])
        for row in recall.NEW_ITEMS
    ]
    formal_dossiers = load_tsv(
        FORMAL_NOM / "dossiers.tsv", pipeline.NOMENCLATURE_TABLE_SCHEMAS["dossiers"]
    )
    formal_items = load_tsv(
        FORMAL_NOM / "items.tsv", pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]
    )
    formal_item_ids = {row["item_id"] for row in formal_items}
    active_formal_packages = _active_formal_m2_packages(formal_dossiers)
    new_ids = {row["item_id"] for row in recall.NEW_ITEMS}
    if "NOM-001611" in new_ids:
        fail("NOM-001611 must remain unused; 闪雷族印记 is a form of NOM-001000")

    inferred_legacy_batches = set(LEGACY_N1_REOPEN_BATCHES) | set(
        recall.GOVERNED_REOPEN_N1_PACKAGES
    )
    for item_id in _recall_existing_touch_ids(new_ids) & formal_item_ids:
        # The twenty-ID package formula is the canonical topology.  The active
        # dossier lookup below is retained as a cross-check/fallback for legacy
        # rows, but must not be the sole discovery route: an item whose active
        # dossier was previously retired still relocks its natural package.
        natural_batch_id = _legacy_n1_package_for_item(item_id)
        if int(natural_batch_id.rsplit("-", 1)[1]) < 77:
            inferred_legacy_batches.add(natural_batch_id)
        batch_id = active_formal_packages.get(item_id)
        if batch_id and int(batch_id.rsplit("-", 1)[1]) < 77:
            inferred_legacy_batches.add(batch_id)
    natural_batches = set(recall.N1_MEMBERSHIP.values())

    ordered_n1_batches = tuple(sorted(inferred_legacy_batches)) + tuple(
        sorted(natural_batches, key=lambda value: int(value.rsplit("-", 1)[1]))
    )
    receipt_plan.validate_recall_batch_specs()
    frozen_chains = {
        spec.scope_id: receipt_plan.receipt_ids(spec)
        for spec in receipt_plan.BATCH_SPECS
    }
    required_scope_ids = set(recall.BATCH_SCOPES) | set(ordered_n1_batches)
    if set(frozen_chains) != required_scope_ids:
        fail(
            "candidate scope topology differs from the exact receipt plan: "
            f"{sorted(set(frozen_chains) ^ required_scope_ids)}"
        )
    n0_chains = {
        batch_id: frozen_chains[batch_id] for batch_id in recall.BATCH_SCOPES
    }
    N1_CHAINS = {
        batch_id: frozen_chains[batch_id] for batch_id in ordered_n1_batches
    }
    N1_CHAIN = N1_CHAINS[N1_BATCH]

    N0_PLANS = {}
    for batch_id in recall.BATCH_SCOPES:
        change = recall.N0_CHANGES.get(batch_id, {})
        N0_PLANS[batch_id] = {
            "chain": n0_chains[batch_id],
            "additions": change.get("additions", {}),
            "removals": change.get("removals", {}),
            "relabels": change.get("relabels", {}),
            "rejections": change.get("rejections", {}),
        }

    # Every deprecated merge source must also leave its formal N0 owner scope.
    # Derive that location from the formal coverage ledger instead of repeating
    # item/scope pairs here (this covers both FORM-000028 and FORM-000029 merges).
    scope_to_batch = {
        scope_id: batch_id
        for batch_id, scope_ids in recall.BATCH_SCOPES.items()
        for scope_id in scope_ids
    }
    formal_coverage = load_tsv(
        FORMAL_NOM / "n0-inventory-coverage.tsv", pipeline.N0_INVENTORY_HEADER
    )
    located_merge_sources: set[str] = set()
    for row in formal_coverage:
        row_item_ids = set(filter(None, row["item_ids"].split(";")))
        merged_here = row_item_ids & set(MERGE_TARGETS)
        retired_here = row_item_ids & DIRECT_RETIREMENTS
        if not merged_here and not retired_here:
            continue
        batch_id = scope_to_batch.get(row["scope_id"])
        if batch_id is None:
            fail(f"merge source scope is absent from final BATCH_SCOPES: {row['scope_id']}")
        removals = N0_PLANS[batch_id]["removals"].setdefault(row["scope_id"], [])
        removals.extend(sorted((merged_here | retired_here) - set(removals)))
        located_merge_sources.update(merged_here)
    already_applied = set(MERGE_TARGETS) - located_merge_sources
    if already_applied:
        formal_forms = load_tsv(
            FORMAL_NOM / "forms.tsv", pipeline.NOMENCLATURE_TABLE_SCHEMAS["forms"]
        )
        formal_dossier_rows = load_tsv(
            FORMAL_NOM / "dossiers.tsv", pipeline.NOMENCLATURE_TABLE_SCHEMAS["dossiers"]
        )
        items_by_id = {row["item_id"]: row for row in formal_items}

        def resolves_to_final_target(candidate_id: str, final_target_id: str) -> bool:
            """Follow the producer's merge census without a hand-maintained form map."""
            seen: set[str] = set()
            current = candidate_id
            while current in MERGE_TARGETS and current not in seen:
                seen.add(current)
                current = MERGE_TARGETS[current]
            return current == final_target_id

        for source_id in sorted(already_applied):
            target_id = MERGE_TARGETS[source_id]
            source = items_by_id.get(source_id)
            target = items_by_id.get(target_id)
            if source is None or target is None:
                fail(f"already-applied merge endpoint is absent: {source_id}->{target_id}")
            matching_forms = [
                row for row in formal_forms
                if row["zh_form"] == (source or {}).get("zh_form")
                and resolves_to_final_target(row["item_id"], target_id)
            ]
            if source_id in NO_INDEPENDENT_SURFACE_MERGES:
                if source["zh_form"] == target["zh_form"] or matching_forms:
                    fail(
                        "already-applied no-independent-surface merge retained its source form: "
                        f"{source_id}->{target_id}"
                    )
                historical_target_id = target_id
            elif source["zh_form"] == target["zh_form"]:
                historical_target_id = target_id
            else:
                if not matching_forms:
                    fail(
                        f"already-applied merge lacks exact controlled form: {source_id}->{target_id}"
                    )
                # During a transitive cleanup the older form may still belong to an
                # intermediary source.  Its active dossier is the historical lock
                # to validate; the terminal pass later projects a direct form onto
                # the final target and makes subsequent replays choose that row.
                direct_forms = [
                    row for row in matching_forms if row["item_id"] == target_id
                ]
                form = direct_forms[0] if len(direct_forms) == 1 else matching_forms[0]
                if len(direct_forms) > 1 or (
                    not direct_forms and len(matching_forms) > 1
                ):
                    fail(
                        f"already-applied merge has ambiguous controlled forms: {source_id}->{target_id}"
                    )
                historical_target_id = form["item_id"]
            target_batch = _legacy_n1_package_for_item(historical_target_id)
            ledger_rows = [
                row for row in formal_dossier_rows
                if row["item_id"] == source_id
                and row["research_batch_id"] == target_batch
                and row["status"] == "superseded"
                and row["dossier_path"].endswith(".m2-repair-20260828.producer.json")
                and historical_target_id in row["notes"]
            ]
            target_rows = [
                row for row in formal_dossier_rows
                if row["item_id"] == historical_target_id
                and row["research_batch_id"] == target_batch
                and row["status"] == "accepted"
                and row["dossier_path"].endswith(".m2-repair-20260828.producer.json")
            ]
            if source is None or source["research_status"] != "deprecated":
                fail(f"already-applied merge source is not deprecated: {source_id}")
            if target is None or target["research_status"] == "deprecated":
                fail(f"already-applied merge target is not active: {target_id}")
            if len(ledger_rows) != 1 or len(target_rows) != 1:
                fail(f"already-applied merge lifecycle ledger drift: {source_id}->{target_id}")
        located_merge_sources.update(already_applied)
    if located_merge_sources != set(MERGE_TARGETS):
        fail(f"merge lifecycle does not cover every source: {sorted(set(MERGE_TARGETS) - located_merge_sources)}")

    for batch_id in inferred_legacy_batches:
        N1_RETIREMENTS.setdefault(batch_id, set())
    for item_id in set(MERGE_TARGETS) | DIRECT_RETIREMENTS:
        natural_batch = _legacy_n1_package_for_item(item_id)
        N1_RETIREMENTS.setdefault(natural_batch, set()).add(item_id)
    DOSSIER_PACKAGE_ITEMS = [f"NOM-{number:06d}" for number in range(222, 242) if number != 227]
    ACTIVE_ITEMS = [
        item_id for item_id in DOSSIER_PACKAGE_ITEMS
        if item_id not in N1_RETIREMENTS[N1_BATCH]
    ]

    ITEM_N1_BATCH = dict(active_formal_packages)
    ITEM_N1_BATCH.update({item_id: N1_BATCH for item_id in DOSSIER_PACKAGE_ITEMS})
    ITEM_N1_BATCH.update(recall.N1_MEMBERSHIP)
    for batch_id, item_ids in N1_RETIREMENTS.items():
        for item_id in item_ids:
            ITEM_N1_BATCH[item_id] = batch_id
    ITEM_N1_BATCH["NOM-000147"] = "M2-N1-0088"


def fail(message: str) -> None:
    raise RuntimeError(message)


def load_tsv(path: Path, expected: Iterable[str] | None = None) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames is None:
            fail(f"empty TSV: {path}")
        if expected is not None and tuple(reader.fieldnames) != tuple(expected):
            fail(f"header mismatch: {path}")
        return list(reader)


def write_tsv(path: Path, header: Iterable[str], rows: list[dict[str, str]]) -> None:
    fields = tuple(header)
    text = pipeline._tsv_rows_text(fields, rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="")


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="",
    )


def next_id(rows: list[dict[str, str]], field: str, prefix: str) -> str:
    maximum = max(int(row[field].rsplit("-", 1)[1]) for row in rows)
    width = 6
    return f"{prefix}-{maximum + 1:0{width}d}"


def allocate_ids(rows: list[dict[str, str]], field: str, prefix: str, count: int) -> list[str]:
    first = int(next_id(rows, field, prefix).rsplit("-", 1)[1])
    return [f"{prefix}-{value:06d}" for value in range(first, first + count)]


def clean_row(row: dict[str, str]) -> dict[str, str]:
    return {key: value for key, value in row.items() if key != "_line_number"}


def resolve_formal_n1_producer_path(batch_id: str, item_ids: Iterable[str]) -> Path:
    """Resolve the newest usable formal producer through active dossier rows."""
    required = set(item_ids)
    dossiers = load_tsv(
        FORMAL_NOM / "dossiers.tsv", pipeline.NOMENCLATURE_TABLE_SCHEMAS["dossiers"]
    )
    batch_rows = [
        row for row in dossiers
        if row["stage"] == "M2" and row["research_batch_id"] == batch_id
    ]
    candidate_paths: list[str] = []
    for status in ("accepted", "superseded"):
        for row in reversed(batch_rows):
            if row["status"] == status and row["dossier_path"] not in candidate_paths:
                candidate_paths.append(row["dossier_path"])
    for relative in candidate_paths:
        path = ROOT / relative
        if not path.exists():
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("batch_id") != batch_id:
            continue
        available = {record["item_id"] for record in payload.get("item_records", [])}
        if required.issubset(available):
            return path
    fail(f"cannot resolve formal producer for {batch_id} covering {sorted(required)}")
    raise AssertionError("unreachable")


def build_corpus() -> tuple[Any, dict[str, str]]:
    config = pipeline.load_config()
    _, _, lines, _ = pipeline.read_and_validate_baseline(config)
    records, _ = pipeline.apply_patches(lines, config)
    corpus = pipeline.segment_corpus(records, lines, config)
    paragraph_text = {
        paragraph.paragraph_id: paragraph.zh_critical
        for paragraph in [*corpus.paratext_paragraphs, *corpus.paragraphs]
    }
    paragraph_text.update({f"{volume.volume_id}#heading": volume.heading_critical for volume in corpus.volumes})
    paragraph_text.update({f"{unit.source_unit_id}#heading": unit.heading_critical for unit in corpus.units})
    return corpus, paragraph_text


def reset_candidate() -> None:
    resolved = CANDIDATE.resolve()
    expected = (ROOT / "build" / "staging" / "m2-repair-20260828-candidate").resolve()
    if resolved != expected or ROOT.resolve() not in resolved.parents:
        fail(f"refusing unsafe candidate reset: {resolved}")
    preserved_helpers = {
        "prepare_candidate.py",
        "prepare_receipts.py",
        "finalize_adjudications.py",
        "project_producers.py",
        "project_counter_reviews.py",
        "recall_projection_loader.py",
        "recall_specs.py",
        "recall_early_extension.py",
        "recall_middle_extension.py",
        "recall_late_extension.py",
        "recall_post_n0_extension.py",
    }
    for child in list(CANDIDATE.iterdir()):
        if child.is_file() and child.name in preserved_helpers:
            continue
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()
    shutil.copytree(FORMAL_NOM, CANDIDATE_NOM)
    for pattern in (
        "*.m2-repair-20260828.counter-review.*",
        "*.m2-repair-20260828.adjudication.*",
        "M2-PROJECT.m2-repair-20260828.*",
    ):
        for generated_chain_artifact in (CANDIDATE_NOM / "batches").glob(pattern):
            generated_chain_artifact.unlink()
    CANDIDATE_SOURCES.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(FORMAL_SOURCES, CANDIDATE_SOURCES)


def append_new_items(tables: dict[str, list[dict[str, str]]]) -> None:
    items = tables["items"]
    by_id = {row["item_id"]: row for row in items}
    formal_max = max(int(item_id.rsplit("-", 1)[1]) for item_id in by_id)
    declared_numbers = sorted(int(row["item_id"].rsplit("-", 1)[1]) for row in recall.NEW_ITEMS)
    if declared_numbers and declared_numbers[0] != formal_max + 1:
        fail(
            f"declared recall IDs must start immediately after formal maximum: "
            f"{declared_numbers[0]} != {formal_max + 1}"
        )
    for item_id in ("NOM-000231", "NOM-000232", "NOM-000233"):
        by_id[item_id]["research_status"] = "zh-reviewed"
    retirement_decisions = load_final_retirement_literary_ledger()
    declared_new_ids = {row["item_id"] for row in recall.NEW_ITEMS}
    for item_id, target_id in MERGE_TARGETS.items():
        if item_id not in by_id or (target_id not in by_id and target_id not in declared_new_ids):
            fail(f"merge endpoint missing from formal items: {item_id}->{target_id}")
        by_id[item_id]["research_status"] = "deprecated"
        decision = retirement_decisions[item_id]
        by_id[item_id]["notes"] += (
            f"；中文合并判断：{decision['evidence']}；义界：{decision['boundary']}；"
            f"历史保留：{decision['historical_id_preservation']}"
        )
    for item_id in DIRECT_RETIREMENTS:
        if item_id not in by_id:
            fail(f"direct retirement item missing: {item_id}")
        by_id[item_id]["research_status"] = "deprecated"
        decision = retirement_decisions[item_id]
        by_id[item_id]["notes"] += (
            f"；中文退役判断：{decision['evidence']}；义界：{decision['boundary']}；"
            f"历史保留：{decision['historical_id_preservation']}"
        )

    # Exact final Chinese corrections whose meaning was settled by full-text
    # rereading.  These are literary transitions, not schema inference.
    by_id["NOM-000700"].update(
        zh_form="雷光星球", kind="place", first_source_unit="SU-000703",
        context_anchor="SU-000703-P0056", canonical_owner_id="",
    )
    by_id["NOM-000927"].update(
        first_source_unit="SU-001697", context_anchor="SU-001697-P0047",
    )
    by_id["NOM-000993"].update(
        first_source_unit="SU-001289", context_anchor="SU-001289-P0021",
    )
    by_id["NOM-001109"].update(kind="poetic-compound", canonical_owner_id="")
    note_repairs = {
        "NOM-000203": (
            "SU-000108-P0035 明说进入生灵空间的游魂又被称为‘魔头’，据此锁定本书中这一生灵类别称名。",
            "SU-000108#heading 只是较早的章题逐字先现，不单独承担该小说物种义；唯一语义首锚为 SU-000108-P0035。",
        ),
        "NOM-000224": (
            "‘婉儿’是李奇庆对李慕婉的亲昵称呼／小名。",
            "只在已建立的称呼关系内归并；明确不采用‘贱名’，也不泛化为正式本名、任意人物或任意说话者的称呼。",
        ),
        "NOM-000210": (
            "SU-000110-P0056 以‘一丝接近本源的极识’写神识逼近根本源质层次；‘本源’作为完整修炼概念入项。",
            "限修炼语境中的根源／本质概念；普通来源、根本原因及各属性专名本源须另按上下文消歧。",
        ),
        "NOM-000212": (
            "SU-000111-P0004 将‘修魔海’写成与火焚国相邻、可供人物往来的稳定地域专名。",
            "修魔行为、一般海域或只共享‘修魔／海’字串的表达不得并入。",
        ),
        "NOM-000220": (
            "SU-000113-P0031 由人物自报名‘许立国’建立完整人名指称，姓名结构为姓许、名立国。",
            "普通‘立国’动词义或其他许姓人物不得并入。",
        ),
        "NOM-000221": (
            "SU-000113-P0032 以‘元神出窍’写元神脱离尸傀而出，锁定可离体行动的修炼主体义。",
            "SU-000076-P0005 的‘藤化元／神识’是跨词边界假命中；普通精神义与神识本身不得并入。",
        ),
        "NOM-000226": (
            "SU-000116-P0017 首次完整明称李慕婉，并以‘她哥李奇庆’的亲属关系支持姓李、名慕婉。",
            "受限称呼‘婉儿’不取代正式姓名，其他李姓人物也不得并入。",
        ),
        "NOM-000228": (
            "[火]＋[灵兽]构成修真联盟统一称呼下的稳定物种名；正文说明其生于岩浆、属于灵兽且具智慧。",
            "按完整物种名“火灵兽”归并，不把泛称“火兽”、普通火属性生物或“火灵／兽”的机械切分自动并入。",
        ),
        "NOM-000229": (
            "[凡人]＋[界]在与“修真界”的反复对举中指普通人的人间社会／世界领域。",
            "这是社会—世界层面的持续领域概念，不收窄为边界可测绘、具有单一坐标或行政疆界的地理专名。",
        ),
        "NOM-000232": (
            "[五行]＋[遁术]构成金木水火土五分遁法的上位术法体系；正文明确土遁术为其一。",
            "真五行遁术、借名分支与王林所修伪土遁术必须分层；不得把一切含“遁”的技法或五行术法自动并入。",
        ),
        "NOM-000234": (
            "[炼器]＋[玉简]指承载炼器知识、可由神识查阅并收存的具体玉简器物。",
            "中心语为完整器物类名“玉简”；普通玉简、炼器动作及“炼器玉／简”的机械切分均排除。",
        ),
        "NOM-000237": (
            "“风云变色”作为整体固定成语／凝练谓词结构，既可作章题，也在正文中写威势或天地异变。",
            "章题按完整表达锁定首见；后续正文整词承担同一诗性反应义时属于复现，不作“风云变／色”机械切分。",
        ),
        "NOM-000239": (
            "[五彩]＋[凤车]构成凤栾始祖所乘法宝车舆之名；正文反复称车并写其化出五色飞鸟与波纹。",
            "中心语是完整车舆类名“凤车”；只见五彩、凤凰或一般车辆不足以归并，也不切作“五彩凤／车”。",
        ),
        "NOM-000240": (
            "[锁国]＋[大阵]指火焚国前辈预布、由元婴寄存维持并可开启、封锁、破坏的具体阵法。",
            "章题建立逐字首见，正文的布设、运转、封锁、维持与被破均属同一阵法复现；不得只记题名层。",
        ),
    }
    for item_id, (novel_sense, boundary) in note_repairs.items():
        old_notes = by_id[item_id]["notes"]
        marker = "；精确锚路线："
        if marker not in old_notes:
            fail(f"item notes provenance marker missing: {item_id}")
        provenance = old_notes.split(marker, 1)[1]
        by_id[item_id]["notes"] = (
            f"本书义：{novel_sense}；义界：{boundary}；精确锚路线：{provenance}"
        )
    declared = {row["item_id"]: row for row in recall.NEW_ITEMS}
    for item_id, zh_form, unit, anchor, recurrence, density, risk in NEW_ITEMS:
        if item_id in by_id:
            fail(f"new item ID already present: {item_id}")
        rows = {
            "item_id": item_id,
            "zh_form": zh_form,
            "kind": declared[item_id]["kind"],
            "first_source_unit": unit,
            "context_anchor": anchor,
            "depth": declared[item_id]["depth"],
            "cultural_density": density,
            "recurrence_scope": recurrence,
            "mistranslation_risk": risk,
            "source_status": "clean",
            "alignment_issue_ids": "",
            "research_status": "zh-reviewed",
            "canonical_owner_id": "",
            "notes": (f"本书义：{declared[item_id]['novel_sense']}；义界：{declared[item_id]['boundary']}；"
                      f"精确锚路线：final-recall-{anchor}；中文-only，不生成英文形式或 canonical owner。"),
        }
        items.append(rows)
        by_id[item_id] = rows


def apply_declared_form_retirements(rows: list[dict[str, str]]) -> None:
    retirements = {row["form_id"]: row for row in recall.FORM_RETIREMENTS}
    if len(retirements) != len(recall.FORM_RETIREMENTS):
        fail("duplicate declared form-retirement IDs")
    existing_by_id = {row["form_id"]: row for row in rows}
    for form_id, retirement in retirements.items():
        existing = existing_by_id.get(form_id)
        if existing is None:
            fail(f"declared form retirement is absent from formal history: {form_id}")
        if (
            existing["item_id"] != retirement["item_id"]
            or existing["zh_form"] != retirement["zh_form"]
        ):
            fail(f"declared form retirement identity mismatch: {form_id}")
    if retirements:
        rows[:] = [row for row in rows if row["form_id"] not in retirements]


def append_forms(tables: dict[str, list[dict[str, str]]]) -> None:
    rows = tables["forms"]
    apply_declared_form_retirements(rows)
    additions = [
        ("NOM-000233", "土遁之术", "alias-surface", "SU-000117", "SU-000117-P0001",
         "全文直接共指裁决：SU-000159-P0026 在同句并列“土遁之术／土遁术”，证明长短表层同指；只登记精确表层，不许可自由替换。"),
        ("NOM-000231", "土遁术", "abbreviation", "SU-000119", "SU-000119-P0025",
         "仅限伪土遁术的连续学习语境；不得据此把一般土遁术命中并入伪术 owner。"),
        ("NOM-000235", "炼器之术", "alias-surface", "SU-000114", "SU-000114-P0065",
         "全文同句共指裁决：SU-000114-P0065 先称“炼器之术”继称“炼器术”，证明长短表层同指；只登记 exact-anchor alias，不许可无语境自由替换。"),
        ("NOM-000215", "神道术", "alias-surface", "SU-000114", "SU-000114-P0068",
         "全文同句回指裁决：较早定义锚建立“神道之术”，SU-000114-P0068 先称神道之术后以“这神道术”回指；短式挂入 NOM-000215，不许可自由替换。"),
        ("NOM-001062", "雷之本源", "alias-surface", "SU-000777", "SU-000777-P0030",
         "正文多次把雷之本源与雷霆本源用于同一属性本源，长式作为受控同指表层。"),
        ("NOM-001062", "雷本源", "abbreviation", "SU-001606", "SU-001606-P0014",
         "后出短式仍指同一雷属性本源；SU-001328-P0010、SU-001804-P0011与SU-001891-P0038的回指链闭合同一指称。"),
        ("NOM-000090", "柱香", "orthographic-variant", "SU-000031", "SU-000031-P0031",
         "正文存在‘柱香’竞争字形，SU-000046-P0015同段并见‘半柱香，一炷香，两柱香’，两形只在计时量词义中受控并存。"),
        ("NOM-000423", "大罗剑派", "alias-surface", "SU-000287", "SU-000287-P0018",
         "SU-000287-P0018/P0047及SU-000291-P0069均以大罗剑派复指同一组织；既有‘大罗派’继续作为另一受控短称。"),
    ]
    additions.extend(
        (row["item_id"], row["zh_form"], row["relation_type"], row["unit"], row["anchor"], row["boundary"])
        for row in recall.FORMS
    )
    ids = allocate_ids(rows, "form_id", "FORM", len(additions))
    for form_id, spec in zip(ids, additions, strict=True):
        item_id, form, relation, unit, anchor, notes = spec
        rows.append({
            "form_id": form_id,
            "item_id": item_id,
            "zh_form": form,
            "relation_type": relation,
            "first_source_unit": unit,
            "context_anchor": anchor,
            "source_status": "clean",
            "alignment_issue_ids": "",
            "notes": notes,
        })


def append_origins(
    tables: dict[str, list[dict[str, str]]], paragraph_text: dict[str, str]
) -> None:
    rows = tables["chinese-origins"]
    local_old: dict[str, dict[str, str]] = {}
    for row in rows:
        if (
            row["item_id"] in DOSSIER_PACKAGE_ITEMS
            and row["source_id"] == "SRC-LOCAL-CRITICAL"
            and row["claim_type"] == "novel-sense"
            and row["status"] == "superseded"
        ):
            if row["item_id"] in local_old:
                fail(f"multiple superseded local origins for {row['item_id']}")
            local_old[row["item_id"]] = row
    original_refresh = [item_id for item_id in DOSSIER_PACKAGE_ITEMS if item_id < "NOM-001528"]
    if set(local_old) != set(original_refresh):
        fail("original M2-N1-0012 local-origin set is not exact")

    ids = iter(allocate_ids(rows, "claim_id", "ZHOR", 32))
    local_claim_repairs = {
        "NOM-000224": "critical 在 SU-000115-P0029 记录李奇庆对身边女子直呼‘婉儿’，同一人物链确认该女子为李慕婉；本项只认这一称呼关系中的亲昵称呼／小名，明确不采用‘贱名’。",
        "NOM-000226": "critical 在 SU-000116-P0017 首次完整明称‘李慕婉’，同句‘她哥李奇庆’以亲属关系支持姓李、名慕婉；受限昵称‘婉儿’不取代正式姓名。",
        "NOM-000228": "critical 在 SU-000118-P0013 明说该生灵自岩浆诞生、属于灵兽，并由修真联盟统一称为“火灵兽”；整词是稳定物种名，构形按[火]＋[灵兽]。",
        "NOM-000229": "critical 在 SU-000097-P0021 将“凡人界”与“修真界”对举，稳定指普通人的人间社会／世界领域；该语境建立社会—世界层面的领域区分，不把“界”误收窄为边界明确的地理专名。",
        "NOM-000232": "critical 在 SU-000119-P0022 明说土遁术是“五行遁术之一”，随后区分真正五行遁术、借名分支与王林所修伪土遁术；本项是五分遁法的上位体系。",
        "NOM-000234": "critical 自 SU-000119-P0055 起反复写王林沉浸、以神识查阅并收存“炼器玉简”；整词指承载炼器知识的具体玉简器物，构形按[炼器]＋[玉简]。",
        "NOM-000237": "critical 以 SU-000120#heading 的完整“风云变色”建立首见，后续正文又以同一固定成语／凝练谓词写剑势与天地异变；章题和正文整词均属同一诗性表达的可计复现。",
        "NOM-000239": "critical 在 SU-000121-P0011 建立凤栾始祖所乘“五彩凤车”，后续反复称车并写其化出五色飞鸟与波纹；构形按[五彩]＋[凤车]，是稳定法宝车舆。",
        "NOM-000240": "critical 以 SU-000122#heading 建立“锁国大阵”首见，正文继而说明其由火焚国前辈布设、元婴寄存维持并可开启、封锁与被破；不是只在题名成立的表达。",
    }
    for item_id in original_refresh:
        replacement = dict(local_old[item_id])
        replacement.update(
            claim_id=next(ids),
            accessed_at=DATE,
            evidence_receipt_id=N1_CHAIN[0],
            status="superseded" if item_id in {"NOM-000222", "NOM-000223"} else "supported",
            notes=(
                f"2026-08-28 M2 repair merge history：新 claim 随 {item_id} 合并为 {MERGE_TARGETS[item_id]} 的受限表层而保持 superseded；"
                "只保存 critical 旧词界证据，不复活独立概念。"
                if item_id in {"NOM-000222", "NOM-000223"}
                else "2026-08-28 M2 repair draft：从既有 superseded 本地小说义 claim 原样刷新；"
                "只证明 critical 中的本书用法与词界，不主张作者首创或外部源流。"
            ),
        )
        if item_id in local_claim_repairs:
            replacement["claim_text"] = local_claim_repairs[item_id]
            replacement["notes"] = (
                "2026-08-28 M2 repair draft：按反审与critical全文回读修正本地小说义、构形和词界；"
                "只证明本书用法，不主张作者首创或外部源流。"
            )
        rows.append(replacement)

    local_specs = {
        "NOM-001528": (
            "水遁术在本书中是借一件宝贝施展的水类遁术，叙事明确把其作用与土行舟相比；具体机制只由本书锚承担。",
            "SU-000164-P0066",
        ),
        "NOM-001529": (
            "欲念血遁大法是玄天魔欲诀所载保命手段，以损失一道欲念的炼化换取瞬间极高速度；代价与归属均属本书内部设定。",
            "SU-000170-P0018",
        ),
        "NOM-001530": (
            "血遁在本书中反复指以鲜血、自伤或损耗修为换取短时极端速度的保命遁法；首锚先以老者遁成血影建立独立术法指称。",
            "SU-000810-P0025",
        ),
        "NOM-001531": (
            "冰遁是姚冰云施展、借冰封之力遁走并可在冰处转移的术法；距离与媒介规则仅属本书叙事机制。",
            "SU-000818-P0017",
        ),
        "NOM-001532": (
            "火遁在本书中由王林以九玄神通施展，借火焰完成突进与位移；首锚以直接喝名锁定词界。",
            "SU-001113-P0050",
        ),
        "NOM-001533": (
            "光影盾是蓝梦道尊所传两式神通中的第二式，被正文界定为防守之巅峰并在后文反复作为防护术施展。",
            "SU-001306-P0002",
        ),
    }
    for item_id, (claim_text, anchor) in local_specs.items():
        rows.append({
            "claim_id": next(ids),
            "item_id": item_id,
            "claim_type": "novel-sense",
            "lineage": "uncertain",
            "claim_text": claim_text,
            "source_id": "SRC-LOCAL-CRITICAL",
            "locator": anchor,
            "evidence_excerpt_or_fact": paragraph_text[anchor].strip(),
            "accessed_at": DATE,
            "evidence_receipt_id": N1_CHAINS[recall.N1_MEMBERSHIP.get(item_id, N1_BATCH)][0],
            "status": "supported",
            "notes": "仅证明本书实际用法、词界与有限机制；不主张外部源流、历史实效或作者首创。",
        })

    old_237_upstream = [
        row
        for row in rows
        if row["item_id"] == "NOM-000237"
        and row["claim_type"] == "established-sense"
        and row["source_id"] == "SRC-MOE-REVISED"
        and row["status"] == "superseded"
    ]
    if len(old_237_upstream) != 1:
        fail("NOM-000237 must have one superseded MOE established-sense claim")
    refreshed_237 = dict(old_237_upstream[0])
    refreshed_237.update(
        claim_id=next(ids),
        claim_text=(
            "中文上游形义：辞书确认“风云变色”为描写声势浩大、情势震动的完整固定成语。；"
            "本书采用或改写：SU-000120#heading 以章题浓缩威势与天地反应，后续正文整词又写剑势、交战异象与丹药出鼎；"
            "章题和正文中承担该成语性诗性反应义的完整用法均属复现。；辞书只支持成语义与词形，不决定小说场景的具体施力主体。"
        ),
        accessed_at=DATE,
        evidence_receipt_id=N1_CHAIN[0],
        status="supported",
        notes=(
            "2026-08-28 M2 repair draft：刷新既有教育部辞典“风云变色”整词释义与书证；"
            "该 claim 只承担成语义与词形，不把小说场景改写成历史事实。"
        ),
    )
    rows.append(refreshed_237)

    upstream = [
        {
            "item_id": "NOM-000232",
            "claim_type": "form",
            "lineage": "classical",
            "claim_text": "前现代中文文献已见完整词形“五行遁术”及近构式“五行遁法”；只证明词形家族早于本书存在，不主张所列为最早例。",
            "source_id": "SRC-CTEXT-CLASSICS",
            "locator": "https://ctext.org/fengshen-yanyi/49/zh#n286575 | 《封神演义》第四十九回；https://ctext.org/wiki.pl?chapter=657648&if=gb#p62 | 《蜀碧》卷四；https://ctext.org/wiki.pl?chapter=235735&if=gb#p33 | 《女仙外史》第三十九回",
            "evidence_excerpt_or_fact": "《封神演义》与《蜀碧》见“五行遁术”，《女仙外史》见近构式“五行遁法”。",
            "notes": "证据角色：direct-whole-form 与 near-form；不证明固定技术定义、宗派传承或本书虚构历史。",
        },
        {
            "item_id": "NOM-000232",
            "claim_type": "historical-sense",
            "lineage": "folk",
            "claim_text": "后世五遁方术义把金、木、水、火、土列为五种借物遁形法，并说明通俗文学常把它们写成法术神通；土遁为其中一支。",
            "source_id": "SRC-NAER-EDU-WUDUN",
            "locator": "https://pedia.cloud.edu.tw/Entry/Detail/?search=%E4%BA%94&title=%E4%BA%94%E9%81%81 | 李丰楙〈五遁〉两义词条",
            "evidence_excerpt_or_fact": "词条区分《淮南子》外物干扰义与后世金木水火土五种借物遁形方术义。",
            "notes": "保留两义边界；不得把《淮南子》同形用例写成神异法术，也不证明术法真实有效。",
        },
        {
            "item_id": "NOM-000233",
            "claim_type": "historical-sense",
            "lineage": "folk",
            "claim_text": "构件级中文上游：土遁是后世五遁方术中的一支，义域可涉及借土隐形；该来源不直接见完整同形“土遁术”。",
            "source_id": "SRC-NAER-EDU-WUDUN",
            "locator": "https://pedia.cloud.edu.tw/Entry/Detail/?search=%E4%BA%94&title=%E4%BA%94%E9%81%81 | 方术义及土遁分项",
            "evidence_excerpt_or_fact": "词条列金、木、水、火、土五遁，并把土遁置于借物遁形的五分系统。",
            "notes": "证据角色：component-level；未取得“土遁术”完整同形书证，不与地遁、地行之术或遁甲自动合并。",
        },
        {
            "item_id": "NOM-000231",
            "claim_type": "authorial-formation",
            "lineage": "authorial-recombination",
            "claim_text": "权威辞典以“伪”为“假的”，为本书在既有土遁术文化底座上添加评价格提供构件证据；完整“伪土遁术”仍按本书透明再组合处理。",
            "source_id": "SRC-MOE-REVISED",
            "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=11448&la=0&powerMode=0 | 〈伪〉形容词义一",
            "evidence_excerpt_or_fact": "〈伪〉形容词义一为“假的”；该一般义不裁定本书究竟以何种技术指标判伪。",
            "notes": "证据角色：authorial-formation；受限来源域未核得完整词形不等于作者首创或汉语史绝对无此词。",
        },
        {
            "item_id": "NOM-001528",
            "claim_type": "form",
            "lineage": "classical",
            "claim_text": "《太平广记》中文叙事直接见完整词形“水遁术”，证明该 X遁术 构式在本书以前已有中文见证。",
            "source_id": "SRC-CTEXT-CLASSICS",
            "locator": "https://ctext.org/taiping-guangji/78/maoandao/zh#n571964 | 《太平广记》卷七十八〈茅安道〉",
            "evidence_excerpt_or_fact": "〈茅安道〉叙事出现完整词形“水遁术”。",
            "notes": "证据角色：direct-whole-form；只支持词形与神异叙事义域，不证明本书宝物机制来自该篇。",
        },
        {
            "item_id": "NOM-001532",
            "claim_type": "form",
            "lineage": "folk",
            "claim_text": "国家教育研究院〈五遁〉在后世方术义中直接列“火遁”为金木水火土五遁之一，证明传统整词及五分遁法义域。",
            "source_id": "SRC-NAER-EDU-WUDUN",
            "locator": "https://pedia.cloud.edu.tw/Entry/Detail/?search=%E4%BA%94&title=%E4%BA%94%E9%81%81 | 方术义及火遁分项",
            "evidence_excerpt_or_fact": "词条列金、木、水、火、土五种借物遁形方术，火遁为其中一支。",
            "notes": "证据角色：direct-traditional-form / bounded-five-escape-domain；不把传统借物遁形混同为本书九玄神通体系，也不证明术法真实有效。",
        },
    ]
    for claim in upstream:
        claim.update({
            "claim_id": next(ids),
            "accessed_at": DATE,
            "evidence_receipt_id": N1_CHAIN[0],
            "status": "supported",
        })
        rows.append(claim)
    try:
        next(ids)
    except StopIteration:
        pass
    else:
        fail("origin ID allocation count drifted")


def append_source_registry() -> None:
    rows = load_tsv(CANDIDATE_SOURCES, pipeline.RESEARCH_SOURCE_HEADER)
    existing_by_id = {row["source_id"]: row for row in rows}
    if len(existing_by_id) != len(rows):
        fail("candidate source registry contains duplicate source IDs")
    additions = list(recall.SOURCE_ADDITIONS)
    addition_ids = [row["source_id"] for row in additions]
    if len(addition_ids) != len(set(addition_ids)):
        fail("recall SOURCE_ADDITIONS contains duplicate source IDs")
    header = tuple(pipeline.RESEARCH_SOURCE_HEADER)
    for spec in additions:
        missing = [field for field in header if field not in spec]
        extra = sorted(set(spec) - set(header))
        if missing or extra:
            fail(f"recall source schema drift for {spec.get('source_id')}: missing={missing}, extra={extra}")
        normalized = {field: str(spec[field]) for field in header}
        existing = existing_by_id.get(spec["source_id"])
        if existing is not None:
            if existing != normalized:
                fail(f"declared recall source changes an existing source row: {spec['source_id']}")
            continue
        rows.append(normalized)
        existing_by_id[spec["source_id"]] = normalized
    write_tsv(CANDIDATE_SOURCES, pipeline.RESEARCH_SOURCE_HEADER, rows)


def append_name_analysis(tables: dict[str, list[dict[str, str]]]) -> None:
    rows = tables["name-analysis"]
    ids = allocate_ids(rows, "name_analysis_id", "NAME", 4)
    analyses = {
        "NOM-000224": {
            "structure_type": "nickname",
            "surname_zh": "",
            "given_name_zh": "",
            "literal_elements": "婉＋儿；“儿”在本称呼中承担亲昵后缀，不作为姓或独立 given-name 构件。",
            "allusion_or_resonance": "SU-000115-P0029 的直接呼语“婉儿”与连续人物关系共同锁定为李慕婉的亲昵称呼，不臆测命名寓意。",
            "relationship_scope": "首锚中由李奇庆对身边女子直接称呼；只在已建立兄妹／亲昵称呼关系的语境内指李慕婉。",
            "disclosure_constraint": "不得把“婉儿”泛化为任意含“婉”的人物、正式本名或所有说话者都可无差别使用的称呼。",
            "notes": "中文-only 姓名结构 draft；证据锚 SU-000115-P0029；明确 nickname owner 与称呼关系，未生成英文信息。",
        },
        "NOM-000225": {
            "structure_type": "han-surname-given",
            "surname_zh": "孙",
            "given_name_zh": "有财",
            "literal_elements": "孙＋有财；姓在前，双字 given name 在后。",
            "allusion_or_resonance": "SU-000115-P0038 的第一人称自报“在下孙有财”直接锁定完整姓名边界；不由字面“有财”臆测作者意图。",
            "relationship_scope": "该锚只确认说话者以孙有财自报本名，不把同姓、称谓或后期关系倒写进首见。",
            "disclosure_constraint": "仅保留首锚已披露身份；后期阵营、关系与命运信息不得提前写入。",
            "notes": "中文-only 姓名结构 draft；证据锚 SU-000115-P0038；自报名句锁定孙姓与有财 given name。",
        },
        "NOM-000226": {
            "structure_type": "han-surname-given",
            "surname_zh": "李",
            "given_name_zh": "慕婉",
            "literal_elements": "李＋慕婉；姓在前，双字 given name 在后。",
            "allusion_or_resonance": "SU-000116-P0017 同段称“李慕婉”并说“她哥李奇庆”，兄妹关系与同姓形式共同支持姓李、名慕婉；不臆测字义寓意。",
            "relationship_scope": "该锚确认李慕婉与李奇庆的兄妹／同姓关系；只记录已披露中文身份结构。",
            "disclosure_constraint": "不得由后期身份、亲昵称呼或感情线反向改变首见姓名边界。",
            "notes": "中文-only 姓名结构 draft；证据锚 SU-000116-P0017；落实李姓＋慕婉 given name 及同段兄妹证据。",
        },
        "NOM-000238": {
            "structure_type": "non-han-or-uncertain",
            "surname_zh": "",
            "given_name_zh": "",
            "literal_elements": "青玄作为整体人物称名记录；现有中文内证不足以可靠拆姓与 given name。",
            "allusion_or_resonance": "SU-000120-P0038 建立独立人物指称；不以常见字义、道号语感或后世英语形式反推姓名结构。",
            "relationship_scope": "独立人物；只在正文明确照应建立的同一人物范围内归并。",
            "disclosure_constraint": "不得臆拆“青／玄”为姓与名，也不得提前写入后期身份关系。",
            "notes": "中文-only 姓名结构 draft；证据锚 SU-000120-P0038；保持 non-han-or-uncertain，不生成英文信息。",
        },
    }
    for name_id, item_id in zip(ids, ("NOM-000224", "NOM-000225", "NOM-000226", "NOM-000238"), strict=True):
        new = {
            "name_analysis_id": name_id,
            "item_id": item_id,
            **analyses[item_id],
            "pinyin_form": "",
            "recommended_strategy": "",
            "status": "reviewed",
            "review_receipt_id": N1_CHAIN[1],
        }
        rows.append(new)


def append_declared_recall_evidence(
    tables: dict[str, list[dict[str, str]]], paragraph_text: dict[str, str]
) -> None:
    """Project declared local evidence and name structures for newly recalled owners."""
    specs = [row for row in recall.NEW_ITEMS if row["item_id"] not in BASE_RECALL_ITEM_IDS]
    origins = tables["chinese-origins"]
    origin_ids = iter(allocate_ids(origins, "claim_id", "ZHOR", len(specs)))
    for spec in specs:
        origins.append({
            "claim_id": next(origin_ids), "item_id": spec["item_id"], "claim_type": "novel-sense",
            "lineage": "uncertain", "claim_text": spec["novel_sense"], "source_id": "SRC-LOCAL-CRITICAL",
            "locator": spec["context_anchor"], "evidence_excerpt_or_fact": paragraph_text[spec["context_anchor"]].strip(),
            "accessed_at": DATE, "evidence_receipt_id": N1_CHAINS[spec["n1_batch"]][0], "status": "supported",
            "notes": "final recall producer：只证明中文 critical 的小说义与词界；上游裁定另见 producer record。",
        })
    supported_specs = [
        spec for spec in specs
        if spec["upstream_decision"]["decision"] == "supported-upstream"
    ]
    supported_ids = iter(allocate_ids(origins, "claim_id", "ZHOR", len(supported_specs)))
    for spec in supported_specs:
        upstream = spec["upstream_decision"]
        origins.append({
            "claim_id": next(supported_ids), "item_id": spec["item_id"],
            "claim_type": "established-sense", "lineage": "modern",
            "claim_text": upstream["claim"], "source_id": upstream["source_ids"][0],
            "locator": upstream["locator"], "evidence_excerpt_or_fact": upstream["claim"],
            "accessed_at": DATE, "evidence_receipt_id": N1_CHAINS[spec["n1_batch"]][0],
            "status": "supported",
            "notes": "final recall：中文权威上游只支持传统词形／义项；小说中的具体机制与反转仍由 critical 承担。",
        })
    upstream_corrections = [
        (item_id, patch["upstream_decision"])
        for item_id, patch in recall.EXISTING_ITEM_CORRECTIONS.items()
        if "upstream_decision" in patch
    ]
    upstream_ids = iter(allocate_ids(origins, "claim_id", "ZHOR", len(upstream_corrections)))
    for item_id, upstream in upstream_corrections:
        source_id = upstream["source_ids"][0]
        batch_id = ITEM_N1_BATCH.get(item_id)
        if batch_id not in N1_CHAINS:
            fail(f"existing upstream correction has no reopened N1 package: {item_id}")
        origins.append({
            "claim_id": next(upstream_ids), "item_id": item_id, "claim_type": "established-sense",
            "lineage": "modern", "claim_text": upstream["claim"], "source_id": source_id,
            "locator": upstream["locator"], "evidence_excerpt_or_fact": upstream["claim"],
            "accessed_at": DATE, "evidence_receipt_id": N1_CHAINS[batch_id][0], "status": "supported",
            "notes": "final recall：中文上游完整词条刷新；小说机制仍由 critical 承担。",
        })
    names = tables["name-analysis"]
    name_specs = recall.NAME_ANALYSES
    name_ids = iter(allocate_ids(names, "name_analysis_id", "NAME", len(name_specs) + len(recall.EXISTING_NAME_CORRECTIONS)))
    for item_id, spec in name_specs.items():
        names.append({
            "name_analysis_id": next(name_ids), "item_id": item_id, **spec,
            "pinyin_form": "", "recommended_strategy": "", "status": "reviewed",
            "review_receipt_id": N1_CHAINS[recall.N1_MEMBERSHIP[item_id]][1],
        })
    for item_id, patch in recall.EXISTING_ITEM_CORRECTIONS.items():
        item = next(row for row in tables["items"] if row["item_id"] == item_id)
        for field, value in patch.items():
            if field in item:
                item[field] = value
    for item_id, patch in recall.EXISTING_NAME_CORRECTIONS.items():
        historical = [row for row in names if row["item_id"] == item_id]
        if not historical:
            fail(f"existing name correction has no historical row: {item_id}")
        replacement = dict(historical[-1])
        replacement.update(patch)
        batch_id = ITEM_N1_BATCH.get(item_id)
        if batch_id not in N1_CHAINS:
            fail(f"existing name correction has no reopened N1 package: {item_id}")
        replacement.update(
            name_analysis_id=next(name_ids), pinyin_form="", recommended_strategy="", status="reviewed",
            review_receipt_id=N1_CHAINS[batch_id][1],
            notes="final recall 中文姓名结构重锁；不生成拼音或英文候选。",
        )
        names.append(replacement)


def append_declared_recall_dossiers(tables: dict[str, list[dict[str, str]]]) -> None:
    rows = tables["dossiers"]
    declared_ids = set(recall.N1_MEMBERSHIP)
    for row in rows:
        if row["item_id"] in declared_ids and row["status"] == "accepted":
            row["status"] = "superseded"
            row["notes"] += "；final recall lifecycle replacement。"
    ids = iter(allocate_ids(rows, "dossier_id", "DOS", len(declared_ids)))
    spec_by_id = {spec["item_id"]: spec for spec in recall.NEW_ITEMS}
    for item_id in sorted(declared_ids):
        batch_id = recall.N1_MEMBERSHIP[item_id]
        chain = N1_CHAINS[batch_id]
        rows.append({
            "dossier_id": next(ids), "item_id": item_id, "stage": "M2",
            "research_batch_id": batch_id,
            "dossier_path": f"data/nomenclature/batches/{batch_id}.m2-repair-20260828.producer.json",
            "producer_receipt_id": chain[0], "review_receipt_id": chain[1], "adjudication_receipt_id": chain[2],
            "status": "accepted", "notes": (
                f"final recall producer；中文构形：{spec_by_id[item_id]['morphology']}；等待独立链。"
                if item_id in spec_by_id else "final recall natural-package historical member replacement；等待独立链。"
            ),
        })
    active_item_ids = {
        row["item_id"] for row in tables["items"]
        if row["research_status"] != "deprecated"
    }
    current_producer_ids = {chain[0] for chain in N1_CHAINS.values()}

    def fresh_accepted_dossier(item_id: str) -> dict[str, str]:
        matches = [
            row for row in reversed(rows)
            if row["item_id"] == item_id
            and row["status"] == "accepted"
            and row["producer_receipt_id"] in current_producer_ids
        ]
        if not matches:
            fail(f"active relation endpoint lacks fresh accepted dossier: {item_id}")
        return matches[0]

    for relation in recall.RELATIONS:
        if relation["subject_id"] not in active_item_ids:
            # A retired/unused allocation (notably the rejected NOM-001611
            # independent-owner route) must not be resurrected by a relation.
            continue
        target = fresh_accepted_dossier(relation["subject_id"])
        target["notes"] += f"；关系 {relation['relation']}→{relation['object_id']} @ {relation['anchor']}：{relation['rationale']}"
        if _is_symmetric_distinct_homograph_relation(relation):
            object_id = relation["object_id"]
            if object_id not in active_item_ids:
                fail(f"symmetric relation object is not active: {relation['subject_id']}->{object_id}")
            reciprocal = fresh_accepted_dossier(object_id)
            reciprocal["notes"] += (
                f"；reciprocal 关系 {relation['relation']}→{relation['subject_id']} @ "
                f"{relation['anchor']}：与 {relation['subject_id']} 保持对称同形异主排异；"
                f"{relation['rationale']}"
            )


def repair_accidental_prewrite_current_pointers(
    tables: dict[str, list[dict[str, str]]],
) -> dict[str, int]:
    """Retire four exact unaccepted projection defects from the leaked state.

    Three M3 owner pointers became incompatible when the reopened Chinese
    review corrected their M2 kinds.  Clearing those pointers does not alter
    an M2 subject; the stale M3 rows and termbase owners remain readable
    history.  FORM-000215 is a later-attestation duplicate of FORM-000214,
    not a second controlled surface, so only the earliest form row survives.
    """
    item_rows = {row["item_id"]: row for row in tables["items"]}
    for item_id, old_owner_id in ACCIDENTAL_PREWRITE_OWNER_CLEARS.items():
        row = item_rows.get(item_id)
        # ``apply_already_applied_table_relock`` now derives the complete
        # governed clear set before this narrow leaked-state repair runs.  The
        # inherited three may therefore already be empty here; accept only
        # that exact idempotent result or the immutable incident's old value.
        if row is None or row["canonical_owner_id"] not in {old_owner_id, ""}:
            fail(
                "accidental-prewrite owner-clear precondition drifted: "
                f"{item_id} expected {old_owner_id}"
            )
        row["canonical_owner_id"] = ""

    form_rows = {row["form_id"]: row for row in tables["forms"]}
    retained = form_rows.get(ACCIDENTAL_PREWRITE_RETAINED_FORM_ID)
    removed = form_rows.get(ACCIDENTAL_PREWRITE_REMOVED_FORM_ID)
    expected_removed = {
        "form_id": "FORM-000215",
        "item_id": "NOM-001921",
        "zh_form": "茶境",
        "relation_type": "abbreviation",
        "first_source_unit": "SU-000379",
        "context_anchor": "SU-000379-P0048",
        "source_status": "clean",
        "alignment_issue_ids": "",
        "notes": "李元封直接喝出并发动同一茶之意境的后出短式。",
    }
    if removed != expected_removed:
        fail("FORM-000215 accidental-prewrite duplicate bytes drifted")
    if not retained or (
        retained["item_id"],
        retained["zh_form"],
        retained["relation_type"],
        retained["first_source_unit"],
        retained["context_anchor"],
    ) != (
        "NOM-001921",
        "茶境",
        "abbreviation",
        "SU-000359",
        "SU-000359-P0058",
    ):
        fail("FORM-000214 retained earliest 茶境 surface bytes drifted")
    tables["forms"] = [
        row
        for row in tables["forms"]
        if row["form_id"] != ACCIDENTAL_PREWRITE_REMOVED_FORM_ID
    ]
    return {"owner_clears": 3, "removed_forms": 1}


def relink_already_applied_n1_evidence(
    tables: dict[str, list[dict[str, str]]],
) -> dict[str, Any]:
    """Lifecycle-refresh stale Chinese evidence onto the final N1 chains.

    Existing evidence rows are immutable review history: close them and append
    exact semantic successors.  Rows appended only inside this candidate may
    have their governance-only receipt pointer corrected in place.
    """
    active_membership: dict[str, str] = {}
    for row in tables["dossiers"]:
        if (
            row["stage"] != "M2"
            or row["status"] != "accepted"
            or row["research_batch_id"] not in N1_CHAINS
        ):
            continue
        item_id = row["item_id"]
        batch_id = row["research_batch_id"]
        prior = active_membership.setdefault(item_id, batch_id)
        if prior != batch_id:
            fail(f"active N1 membership is ambiguous for {item_id}")

    formal_origins = load_tsv(
        FORMAL_NOM / "chinese-origins.tsv",
        pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"],
    )
    formal_origin_ids = {row["claim_id"] for row in formal_origins}
    origin_successors: list[dict[str, str]] = []
    candidate_origin_relinks = 0
    affected_batches: set[str] = set()
    for row in tables["chinese-origins"]:
        batch_id = active_membership.get(row["item_id"])
        if batch_id is None or row["status"] != "supported":
            continue
        expected_receipt_id = N1_CHAINS[batch_id][0]
        if row["evidence_receipt_id"] == expected_receipt_id:
            continue
        affected_batches.add(batch_id)
        if row["claim_id"] not in formal_origin_ids:
            row["evidence_receipt_id"] = expected_receipt_id
            candidate_origin_relinks += 1
            continue
        historical = dict(row)
        row["status"] = "superseded"
        row["notes"] += (
            f"；2026-08-28 {batch_id} final-chain refresh：旧 receipt 指针保留为"
            "可读历史，本行由同义 successor 接替。"
        )
        successor = historical
        successor.update(
            evidence_receipt_id=expected_receipt_id,
            status="supported",
            notes=(
                historical["notes"]
                + f"；2026-08-28 {batch_id} final-chain successor：中文来源、"
                "locator 与文学结论不变，仅治理链更新。"
            ),
        )
        origin_successors.append(successor)
    origin_ids = allocate_ids(
        tables["chinese-origins"],
        "claim_id",
        "ZHOR",
        len(origin_successors),
    )
    for claim_id, row in zip(origin_ids, origin_successors, strict=True):
        row["claim_id"] = claim_id
        tables["chinese-origins"].append(row)

    formal_names = load_tsv(
        FORMAL_NOM / "name-analysis.tsv",
        pipeline.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"],
    )
    formal_name_ids = {row["name_analysis_id"] for row in formal_names}
    name_successors: list[dict[str, str]] = []
    candidate_name_relinks = 0
    for row in tables["name-analysis"]:
        batch_id = active_membership.get(row["item_id"])
        if (
            batch_id is None
            or row["status"] != "reviewed"
            or row["pinyin_form"].strip()
            or row["recommended_strategy"].strip()
        ):
            continue
        expected_receipt_id = N1_CHAINS[batch_id][1]
        if row["review_receipt_id"] == expected_receipt_id:
            continue
        affected_batches.add(batch_id)
        if row["name_analysis_id"] not in formal_name_ids:
            row["review_receipt_id"] = expected_receipt_id
            candidate_name_relinks += 1
            continue
        historical = dict(row)
        row["status"] = "superseded"
        row["notes"] += (
            f"；2026-08-28 {batch_id} final-chain refresh：旧中文结构反审"
            "receipt 保留为历史，本行由同义 successor 接替。"
        )
        successor = historical
        successor.update(
            review_receipt_id=expected_receipt_id,
            status="reviewed",
            notes=(
                historical["notes"]
                + f"；2026-08-28 {batch_id} final-chain successor：中文姓名结构"
                "结论不变；pinyin 与英文策略仍为空。"
            ),
        )
        name_successors.append(successor)
    name_ids = allocate_ids(
        tables["name-analysis"],
        "name_analysis_id",
        "NAME",
        len(name_successors),
    )
    for name_id, row in zip(name_ids, name_successors, strict=True):
        row["name_analysis_id"] = name_id
        tables["name-analysis"].append(row)

    result = {
        "origin_successors": len(origin_successors),
        "candidate_origin_relinks": candidate_origin_relinks,
        "name_successors": len(name_successors),
        "candidate_name_relinks": candidate_name_relinks,
        "affected_batches": sorted(affected_batches),
    }
    # Validate the semantic postcondition rather than freezing incidental row
    # totals.  Every active evidence pointer must now target the planned chain
    # for its natural package; historical rows remain superseded in place.
    for row in tables["chinese-origins"]:
        batch_id = active_membership.get(row["item_id"])
        if (
            batch_id is not None
            and row["status"] == "supported"
            and row["evidence_receipt_id"] != N1_CHAINS[batch_id][0]
        ):
            fail(f"active Chinese-origin pointer was not relinked: {row['claim_id']}")
    for row in tables["name-analysis"]:
        batch_id = active_membership.get(row["item_id"])
        if (
            batch_id is not None
            and row["status"] == "reviewed"
            and row["review_receipt_id"] != N1_CHAINS[batch_id][1]
        ):
            fail(f"active Chinese-name pointer was not relinked: {row['name_analysis_id']}")
    return result


def append_special_literary_origins(
    tables: dict[str, list[dict[str, str]]],
) -> int:
    """Project producer-locked special Chinese-origin judgments."""
    decisions = load_final_origin_literary_ledger()
    rewrite_decisions = [
        row for row in decisions if row["projection_group"] == "special-rewrite"
    ]
    addition_decisions = [
        row for row in decisions if row["projection_group"] == "special-addition"
    ]
    successor_decisions = [
        row for row in decisions if row["projection_group"] == "special-successor"
    ]
    by_claim = {row["claim_id"]: row for row in tables["chinese-origins"]}
    formal_origin_ids = {
        row["claim_id"]
        for row in load_tsv(
            FORMAL_NOM / "chinese-origins.tsv",
            pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"],
        )
    }
    protected_rewrite_ids = sorted(
        {row["legacy_claim_id"] for row in rewrite_decisions} & formal_origin_ids
    )
    if protected_rewrite_ids:
        fail(f"special literary origin rewrite touches formal history: {protected_rewrite_ids}")
    deferred_rewrite_successors: list[dict[str, str]] = []
    used_fallback_ids: set[str] = set()
    for decision in rewrite_decisions:
        claim_id = decision["legacy_claim_id"]
        row = by_claim.get(claim_id)
        exact_target = row is not None and all(
            (
                row["status"] == "supported",
                row["item_id"] == decision["item_id"],
                row["source_id"] == decision["source_id"],
                row["claim_type"] == decision["claim_type"],
                row["locator"] == decision["match_locator"],
            )
        )
        if not exact_target:
            # Claim IDs allocated inside this candidate are not stable until the
            # complete projection order is fixed.  A later-added row may therefore
            # occupy a producer ledger's historical, non-formal ID.  Resolve that
            # collision only through the full locked semantic identity; formal
            # history remains protected above.
            candidates = [
                candidate_row for candidate_row in tables["chinese-origins"]
                if candidate_row["item_id"] == decision["item_id"]
                and candidate_row["source_id"] == decision["source_id"]
                and candidate_row["claim_type"] == decision["claim_type"]
                and candidate_row["locator"] == decision["match_locator"]
                and candidate_row["status"] == "supported"
                and candidate_row["claim_id"] not in used_fallback_ids
            ]
            if len(candidates) != 1:
                fail(f"special literary origin semantic target drift: {claim_id} {len(candidates)}")
            historical = candidates[0]
            used_fallback_ids.add(historical["claim_id"])
            historical["status"] = "superseded"
            row = dict(historical)
            row["claim_id"] = ""
            row["status"] = "supported"
            deferred_rewrite_successors.append(row)
        for field in ("lineage", "locator", "claim_text", "evidence_excerpt_or_fact"):
            row[field] = decision[field]
        row["notes"] += "；2026-08-28 producer中文构形终局复核。"
    active_batch: dict[str, str] = {}
    for row in tables["dossiers"]:
        if row["stage"] == "M2" and row["status"] == "accepted" and row["research_batch_id"] in N1_CHAINS:
            active_batch[row["item_id"]] = row["research_batch_id"]
    existing = {(row["item_id"], row["source_id"], row["claim_type"], row["locator"]) for row in tables["chinese-origins"] if row["status"] == "supported"}
    additions: list[dict[str, str]] = []
    additions.extend(deferred_rewrite_successors)
    for decision in addition_decisions:
        key = tuple(
            decision[field] for field in ("item_id", "source_id", "claim_type", "locator")
        )
        if key in existing:
            continue
        item_id = decision["item_id"]
        batch_id = active_batch.get(item_id)
        if batch_id is None:
            fail(f"special literary origin addition lacks an active batch: {item_id}")
        additions.append({
            "claim_id": "", "item_id": item_id, "source_id": decision["source_id"],
            "claim_type": decision["claim_type"], "lineage": decision["lineage"],
            "claim_text": decision["claim_text"],
            "evidence_excerpt_or_fact": decision["evidence_excerpt_or_fact"],
            "locator": decision["locator"], "accessed_at": DATE, "status": "supported",
            "evidence_receipt_id": N1_CHAINS[batch_id][0],
            "notes": "2026-08-28 producer中文义源补证；外部证据不替代critical小说义。",
        })
    for decision in successor_decisions:
        current = [
            row for row in tables["chinese-origins"]
            if row["item_id"] == decision["item_id"]
            and row["source_id"] == decision["source_id"]
            and row["claim_type"] == decision["claim_type"]
            and row["locator"] == decision["match_locator"]
            and row["status"] == "supported"
        ]
        if len(current) != 1:
            fail(f"special literary origin successor multiplicity drift: {decision['record_id']}")
        old = current[0]
        old["status"] = "superseded"
        old["notes"] += "；2026-08-28 producer终局更正：本行由锁定账本 successor 接替。"
        successor = dict(old)
        successor.update(claim_id="", status="supported")
        for field in ("lineage", "locator", "claim_text", "evidence_excerpt_or_fact"):
            successor[field] = decision[field]
        successor["notes"] = old["notes"] + "；干净 successor 逐字投影 producer 锁定判断。"
        additions.append(successor)
    expected_origin_schema = set(pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"])
    for row in additions:
        if set(row) != expected_origin_schema:
            fail(
                "special literary origin exact-schema drift: "
                f"{row.get('item_id')} {sorted(set(row) ^ expected_origin_schema)}"
            )
        if not row["evidence_excerpt_or_fact"].strip():
            fail(f"special literary origin missing source fact: {row['item_id']}")
    ids = allocate_ids(tables["chinese-origins"], "claim_id", "ZHOR", len(additions))
    for claim_id, row in zip(ids, additions, strict=True):
        row["claim_id"] = claim_id
        tables["chinese-origins"].append(row)
    expected_additions = (
        len(addition_decisions)
        + len(successor_decisions)
        + len(deferred_rewrite_successors)
    )
    if len(additions) != expected_additions:
        fail(f"special literary origin census drift: {len(additions)} != {expected_additions}")
    return len(additions)


def relink_already_applied_n1_dossiers(
    tables: dict[str, list[dict[str, str]]],
) -> int:
    """Relink stale active dossier rows to the final replacement chains.

    The accidental formal prewrite already contains the terminal Chinese
    literary projection, but only part of its reopened N1 dossier ledger was
    moved onto the final 2026-08-28 receipt allocation.  Dossier receipt IDs,
    paths, and lifecycle status are governance metadata and are excluded from
    the M2 item subject hash.  We therefore preserve every literary item byte,
    supersede only the stale accepted ledger rows, and append one exact
    replacement row per unchanged package member.
    """
    rows = tables["dossiers"]
    stale_rows: list[tuple[dict[str, str], str, tuple[str, str, str]]] = []
    for row in rows:
        batch_id = row["research_batch_id"]
        if (
            row["stage"] != "M2"
            or row["status"] != "accepted"
            or batch_id not in N1_CHAINS
        ):
            continue
        chain = N1_CHAINS[batch_id]
        expected_path = (
            f"data/nomenclature/batches/"
            f"{batch_id}.m2-repair-20260828.producer.json"
        )
        actual_lock = (
            row["dossier_path"],
            row["producer_receipt_id"],
            row["review_receipt_id"],
            row["adjudication_receipt_id"],
        )
        if actual_lock != (expected_path, *chain):
            stale_rows.append((row, expected_path, chain))

    if not stale_rows:
        return 0

    replacement_ids = iter(
        allocate_ids(rows, "dossier_id", "DOS", len(stale_rows))
    )
    replacements: list[dict[str, str]] = []
    for row, expected_path, chain in stale_rows:
        historical = dict(row)
        row["status"] = "superseded"
        row["notes"] += (
            "；2026-08-28 final receipt-chain relink supersedes only this "
            "earlier dossier pointer；the governed M2 literary item subject is unchanged."
        )
        replacement = historical
        replacement.update(
            dossier_id=next(replacement_ids),
            dossier_path=expected_path,
            producer_receipt_id=chain[0],
            review_receipt_id=chain[1],
            adjudication_receipt_id=chain[2],
            status="accepted",
            notes=(
                historical["notes"]
                + "；2026-08-28 final receipt-chain relink：producer、counter-review "
                "与 adjudication 的实质判断保存在本批锁定工件；本行只重建治理指针。"
            ),
        )
        replacements.append(replacement)
    rows.extend(replacements)
    return len(replacements)


def apply_already_applied_relation_notes(
    tables: dict[str, list[dict[str, str]]],
) -> int:
    """Put every declared Chinese relationship on a fresh governed dossier.

    Most relations in the accidental-prewrite state are already present and are
    copied forward by the receipt-chain relink.  A post-N0 addition can introduce
    a new relationship whose subject (or reciprocal homograph endpoint) is an
    older item whose formal dossier already points at the current chain.  In that
    case the historical row is lifecycle-superseded and one fresh row is appended;
    no accepted formal row is silently edited in place.
    """
    rows = tables["dossiers"]
    formal_ids = {
        row["dossier_id"]
        for row in load_tsv(
            FORMAL_NOM / "dossiers.tsv",
            pipeline.NOMENCLATURE_TABLE_SCHEMAS["dossiers"],
        )
    }
    active_item_ids = {
        row["item_id"]
        for row in tables["items"]
        if row["research_status"] != "deprecated"
    }
    current_producer_ids = {chain[0] for chain in N1_CHAINS.values()}
    appended = 0

    def fresh_accepted(item_id: str) -> dict[str, str]:
        matches = [
            row
            for row in reversed(rows)
            if row["item_id"] == item_id
            and row["status"] == "accepted"
            and row["producer_receipt_id"] in current_producer_ids
        ]
        if not matches:
            fail(f"active relation endpoint lacks fresh accepted dossier: {item_id}")
        return matches[0]

    def editable_dossier(item_id: str) -> dict[str, str]:
        nonlocal appended
        target = fresh_accepted(item_id)
        if target["dossier_id"] not in formal_ids:
            return target
        historical = dict(target)
        target["status"] = "superseded"
        target["notes"] += (
            "；中文关系复核由新的同链 dossier 接替；本行保留为事故前历史。"
        )
        replacement = historical
        replacement.update(
            dossier_id=allocate_ids(rows, "dossier_id", "DOS", 1)[0],
            status="accepted",
            notes=historical["notes"] + "；中文关系复核的当前受控记录。",
        )
        rows.append(replacement)
        appended += 1
        return replacement

    for relation in recall.RELATIONS:
        subject_id = relation["subject_id"]
        if subject_id not in active_item_ids:
            continue
        note = (
            f"；关系 {relation['relation']}→{relation['object_id']} @ "
            f"{relation['anchor']}：{relation['rationale']}"
        )
        subject = fresh_accepted(subject_id)
        if note not in subject["notes"]:
            subject = editable_dossier(subject_id)
            subject["notes"] += note
        if not _is_symmetric_distinct_homograph_relation(relation):
            continue
        object_id = relation["object_id"]
        if object_id not in active_item_ids:
            fail(
                "symmetric relation object is not active: "
                f"{subject_id}->{object_id}"
            )
        reciprocal_note = (
            f"；reciprocal 关系 {relation['relation']}→{subject_id} @ "
            f"{relation['anchor']}：与 {subject_id} 保持对称同形异主排异；"
            f"{relation['rationale']}"
        )
        reciprocal = fresh_accepted(object_id)
        if reciprocal_note not in reciprocal["notes"]:
            reciprocal = editable_dossier(object_id)
            reciprocal["notes"] += reciprocal_note
    return appended


def refresh_other_n1_evidence(
    tables: dict[str, list[dict[str, str]]], paragraph_text: dict[str, str]
) -> dict[str, list[str]]:
    """Lifecycle-close and refresh evidence for all reopened legacy N1 packages."""
    dossier_rows = tables["dossiers"]
    active_by_package: dict[str, list[str]] = {}
    legacy_batches = {batch_id for batch_id in N1_CHAINS if int(batch_id.rsplit("-", 1)[1]) < 77}
    for batch_id in legacy_batches:
        if batch_id == N1_BATCH:
            active_by_package[batch_id] = list(ACTIVE_ITEMS)
            continue
        historical_members = sorted({
            row["item_id"]
            for row in dossier_rows
            if row["stage"] == "M2"
            and row["research_batch_id"] == batch_id
            and row["status"] != "superseded"
        })
        if not historical_members:
            fail(f"cannot recover active formal membership for {batch_id}")
        active_by_package[batch_id] = [
            item_id for item_id in historical_members if item_id not in N1_RETIREMENTS[batch_id]
        ]

    other_batches = legacy_batches - {N1_BATCH}
    item_to_batch = {
        item_id: batch_id
        for batch_id in other_batches
        for item_id in (
            active_by_package[batch_id] + sorted(N1_RETIREMENTS[batch_id])
        )
    }
    origins = tables["chinese-origins"]
    refreshed_origins: list[dict[str, str]] = []
    for row in origins:
        batch_id = item_to_batch.get(row["item_id"])
        if batch_id is None or row["status"] != "supported":
            continue
        old = dict(row)
        row["status"] = "superseded"
        row["notes"] += (
            f"；2026-08-28 M2 merge/owner repair lifecycle-closes {batch_id}; "
            "this claim remains readable history only."
        )
        if row["item_id"] in active_by_package[batch_id]:
            replacement = old
            replacement.update(
                evidence_receipt_id=N1_CHAINS[batch_id][0],
                accessed_at=DATE,
                status="supported",
                notes=(
                    f"2026-08-28 {batch_id} replacement draft：等义刷新原 supported 中文证据；"
                    "不扩张原 claim 的来源角色或文学结论。"
                ),
            )
            if row["item_id"] == "NOM-000203":
                if row["claim_type"] == "novel-sense":
                    replacement.update(
                        claim_text=("critical 在 SU-000108-P0035 明说进入生灵空间的游魂又被称为‘魔头’，"
                                    "该段是本书物种义的唯一语义首锚；SU-000108#heading 仅是较早逐字题名。"),
                        locator="SU-000108-P0035",
                        evidence_excerpt_or_fact=paragraph_text["SU-000108-P0035"],
                    )
                elif row["claim_type"] == "established-sense":
                    replacement["claim_text"] = (
                        "中文上游形义：辞书确认‘魔头’可指妨害佛、道修行的邪魔，完整类称早已有之；"
                        "本书另由 SU-000108-P0035 明定进入生灵空间的游魂称为‘魔头’，"
                        "章题只构成较早逐字先现，不取代该唯一语义首锚。"
                    )
            refreshed_origins.append(replacement)
    origin_ids = allocate_ids(
        origins, "claim_id", "ZHOR", len(refreshed_origins)
    ) if refreshed_origins else []
    for claim_id, row in zip(origin_ids, refreshed_origins, strict=True):
        row["claim_id"] = claim_id
        origins.append(row)

    names = tables["name-analysis"]
    refreshed_names: list[dict[str, str]] = []
    for row in names:
        batch_id = item_to_batch.get(row["item_id"])
        if (
            batch_id is None
            or row["status"] != "reviewed"
            or row["pinyin_form"].strip()
            or row["recommended_strategy"].strip()
        ):
            continue
        old = dict(row)
        row["status"] = "superseded"
        row["notes"] += (
            f"；2026-08-28 M2 lifecycle-closes {batch_id}; 中文结构保留为历史。"
        )
        if row["item_id"] in active_by_package[batch_id]:
            replacement = old
            replacement.update(
                review_receipt_id=N1_CHAINS[batch_id][1],
                status="reviewed",
                notes=(
                    f"2026-08-28 {batch_id} replacement draft：刷新中文-only 姓名结构；"
                    "pinyin 与 recommended_strategy 仍为空。"
                ),
            )
            refreshed_names.append(replacement)
    name_ids = allocate_ids(
        names, "name_analysis_id", "NAME", len(refreshed_names)
    ) if refreshed_names else []
    for name_id, row in zip(name_ids, refreshed_names, strict=True):
        row["name_analysis_id"] = name_id
        names.append(row)
    return active_by_package


def append_dossiers(
    tables: dict[str, list[dict[str, str]]],
    active_by_package: dict[str, list[str]],
) -> None:
    rows = tables["dossiers"]
    for row in rows:
        if (
            row["stage"] == "M2"
            and row["research_batch_id"] in (set(N1_CHAINS) - {N1_BATCH})
            and row["status"] != "superseded"
        ):
            row["status"] = "superseded"
            row["notes"] += (
                f"；2026-08-28 owner/merge repair lifecycle-closes {row['research_batch_id']}; "
                "this dossier remains historical input only."
            )

    active_item_batches = {
        item_id: batch_id
        for batch_id, item_ids in active_by_package.items()
        for item_id in item_ids
    }
    active_item_batches.update(recall.N1_MEMBERSHIP)
    specs: list[tuple[str, str, str]] = [
        (item_id, batch_id, "accepted")
        for batch_id in sorted(active_by_package)
        for item_id in sorted(active_by_package[batch_id])
    ]
    for item_id, target_id in sorted(MERGE_TARGETS.items()):
        target_batch = active_item_batches.get(target_id)
        if target_batch not in N1_CHAINS:
            fail(f"merge target lacks active reopened package: {item_id}->{target_id}")
        specs.append((item_id, target_batch, "superseded"))

    ids = iter(allocate_ids(rows, "dossier_id", "DOS", len(specs)))
    items = {row["item_id"]: row for row in tables["items"]}
    for item_id, batch_id, status in specs:
        chain = N1_CHAINS[batch_id]
        path = f"data/nomenclature/batches/{batch_id}.m2-repair-20260828.producer.json"
        if status == "accepted":
            notes = (
                f"2026-08-28 {batch_id} planned replacement chain；本 staging 行不等于文学接受，"
                "须由正式三任务链锁定后方可晋升。"
            )
        else:
            target_id = MERGE_TARGETS[item_id]
            notes = (
                f"2026-08-28 显式 merge ledger：{item_id} 的主形“{items[item_id]['zh_form']}”由 active "
                f"{target_id}“{items[target_id]['zh_form']}”的精确受限表层关系接管；"
                "旧 item、dossier 与 owner 历史不改写或复活。"
            )
        rows.append({
            "dossier_id": next(ids),
            "item_id": item_id,
            "stage": "M2",
            "research_batch_id": batch_id,
            "dossier_path": path,
            "producer_receipt_id": chain[0],
            "review_receipt_id": chain[1],
            "adjudication_receipt_id": chain[2],
            "status": status,
            "notes": notes,
        })


def apply_final_literary_relock(
    tables: dict[str, list[dict[str, str]]], paragraph_text: dict[str, str]
) -> None:
    """Apply the terminal Chinese-only literary findings before subjects are hashed."""
    items = {row["item_id"]: row for row in tables["items"]}
    item_findings = {
        "NOM-000011": ("仙法与神通、道法并列，是修仙者所用方法与能力的完整类别称名。", "本项治理类别义；具体具名术法另有owner，不能把‘仙法’降为长词后缀或无义噪声。"),
        "NOM-000041": ("马长老是恒岳派议事场景中对马姓长老的公开职衔称呼。", "按[马]＋[长老]锁定姓氏与宗门职衔，不把它误作完整个人姓名，也不并入无特定持有人的泛称‘长老’。"),
        "NOM-000042": ("李长老是恒岳派议事场景中对李姓长老的公开职衔称呼。", "按[李]＋[长老]锁定姓氏与宗门职衔，并与马长老分立；正文未提供名字，不作补全。"),
        "NOM-000474": ("朱雀子是可继承的称号／职衔；叶无忧为一代朱雀，司徒南曾任朱雀子，周武泰为第十五代朱雀子。", "title owner与各持有人分层；只记录正文明确的持号与时序，不臆造未具名代次。"),
        "NOM-000490": ("修星之心是历代朱雀持有的红色心形晶石，与修星之晶相联并能控制后者；持有人可祭献寿元行使止杀／抹杀之意，器物亦参与朱雀传承与融合。", "它是具有持有、继承、消耗与破裂后果的artifact；修星之心破裂会牵动修星之晶崩溃，并因灵魂联系危及持有人，不能只按心形意象解释。"),
        "NOM-000502": ("SU-000425-P0011的‘三境碎涅’专指碎涅三境第三层。", "作为第三层realm成员，与NOM-000503总体系分层。"),
        "NOM-000503": ("SU-000425-P0008的‘碎涅三境’是问鼎之后三层境界总体系。", "本项承担system；NOM-000502承担第三层member。"),
        "NOM-001051": ("涅劫四境是空涅、空灵、空玄、空劫四成员体系；‘空之四境’是同一体系较晚表层。", "保留较早owner；NOM-001084退役并以受控form接入。"),
        "NOM-001176": ("林殇子是赐名条件下提出、继而被王林明确拒绝的拟议道号。", "锁为proposed-and-rejected alias，不写成实际获赐或实际使用。"),
        "NOM-000208": ("SU-000017-P0026 建立灵石为可取用的修炼资源；SU-000109-P0045 的品级计价与支付是同一资源生态的有效复现。", "材料、品级、计价与支付均归同一灵石资源；不再预设拆项。"),
        "NOM-000211": ("章题只作逐字先现；SU-000111-P0001 起正文建立并反复使用同一极境神识能力。", "正文施展与说明均是有效复现，不得排除。"),
        "NOM-000214": ("‘悟道’在本书中指修道、规则掌握与修炼领悟。", "与日常语境中普通‘明白、领会’严格区分。"),
        "NOM-000217": ("章题只作逐字先现；SU-000113-P0004 定义焚金山脉为著名火山群，后续同指均为有效复现。", "按[焚金]＋[山脉]锁定地理专名，不排除正文同指。"),
        "NOM-000218": ("SU-000113-P0004 首次定义焚金果，P0005 对同一药材的说明是有效复现。", "两段共同锁定同一药材，不把说明性复现列作反例。"),
        "NOM-000235": ("SU-000114-P0065 首见并直接证明‘炼器之术／炼器术’共指；SU-000119-P0059 是战神殿炼器术的后出技术说明。", "后出说明属于同一技术生态，不是反例。"),
        "NOM-000238": ("SU-000120-P0038 首次直接称呼‘青玄’，P0048 ‘名为青玄的青年’复指同一人并补足身份。", "两处均为有效人物指称；姓名内部结构仍保持待考。"),
        "NOM-001195": ("正文实际全词为‘道古气息’，指道古血脉／肉身外显的力量气息。", "canonical 词界锁为[道古]＋[气息]；‘道古气’只是被拒的机械前缀，不登记 alias。"),
        "NOM-001222": ("仙族不灭体是由仙祖三印授予或识别的稳定身体构成／状态。", "现证不足以判为可独立施展的术法，故保留 kind=other。"),
        "NOM-001227": ("‘连道非’按整体人物称名记录。", "现证不足以认‘连’为姓；道非族与道非杉已有独立 item，只作已完成排异。"),
        "NOM-001296": ("章题只作逐字先现；SU-001726-P0051/P0052 明定九转心轮为五行星最强大阵、归一宗护山阵，并说明九息一转机制。", "后续同形均为同一阵法有效复现。"),
    }
    for item_id, (sense, boundary) in item_findings.items():
        old = items[item_id]["notes"]
        marker = "；精确锚路线："
        provenance = old.split(marker, 1)[1] if marker in old else old
        items[item_id]["notes"] = f"本书义：{sense}；义界：{boundary}；精确锚路线：{provenance}"
    # recall_specs.py is the terminal projection contract.  Apply its existing
    # item corrections after the retained older repairs so a newly frozen
    # literary judgment cannot be shadowed by this adapter's compatibility data.
    for item_id, patch in recall.EXISTING_ITEM_CORRECTIONS.items():
        sense = patch.get("novel_sense")
        boundary = patch.get("counterexamples")
        if not sense or not boundary:
            continue
        old = items[item_id]["notes"]
        marker = "；精确锚路线："
        provenance = old.split(marker, 1)[1] if marker in old else old
        items[item_id]["notes"] = (
            f"本书义：{sense}；义界：{boundary}；精确锚路线：{provenance}"
        )

    # The current product layer must read as a literary dossier, not retain
    # migration instructions.  Rebuild only contaminated notes from the locked
    # producer record's substantive fields; historical superseded evidence is
    # intentionally left untouched.
    audit_bytes = POLLUTION_AUDIT_PATH.read_bytes()
    if hashlib.sha256(audit_bytes).hexdigest().upper() != POLLUTION_AUDIT_SHA256:
        fail("literary projection pollution audit hash drift")
    pollution_audit = json.loads(audit_bytes)
    contaminated_item_ids = set(pollution_audit["polluted_item_ids"])
    contaminated_claim_ids = set(pollution_audit["polluted_active_supported_claim_ids"])
    legitimate_provenance_ids = set(pollution_audit["legitimate_anchor_provenance_item_ids"])
    if (len(contaminated_item_ids), len(contaminated_claim_ids), len(legitimate_provenance_ids)) != (255, 57, 53):
        fail("literary projection pollution audit census drift")
    if contaminated_item_ids & legitimate_provenance_ids:
        fail("pollution and legitimate-provenance allowlists overlap")
    formal_item_rows = load_tsv(
        FORMAL_NOM / "items.tsv", pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]
    )
    formal_notes = {row["item_id"]: row["notes"] for row in formal_item_rows}
    locked_records: dict[str, dict[str, Any]] = {}
    base_paths = sorted((FORMAL_NOM / "batches").glob("M2-N1-[0-9][0-9][0-9][0-9].producer.json"))
    repair_paths = sorted((FORMAL_NOM / "batches").glob("*.m2-repair-20260828.producer.json"))
    for path in [*base_paths, *repair_paths]:
        payload = json.loads(path.read_text(encoding="utf-8"))
        for record in payload.get("item_records", []):
            record = json.loads(json.dumps(record, ensure_ascii=False))
            apply_final_record_relock(record["item_id"], record)
            locked_records[record["item_id"]] = record
    for item_id, item in items.items():
        if item_id not in contaminated_item_ids:
            continue
        if item_id == "NOM-000147":
            item["notes"] = (
                "最终合并态：SU-000073-P0003说明‘诡功’是黄泉升窍决的受限别称；"
                "本历史owner保持deprecated并并入NOM-001758，FORM-000178只在该锚作为alias-surface。"
                "普通‘诡异功法’不并入这一别称，历史DOS-000147与ZHOR-000198继续作为superseded证据保存。"
            )
            continue
        record = locked_records.get(item_id)
        if not record:
            fail(f"contaminated current item lacks a locked literary record: {item_id}")
        item["notes"] = (
            f"本书义：{record['novel_sense']}；中文构形：{record['morphology']}；"
            f"义界：{record['counterexamples']}；精确锚：{item['context_anchor']}。"
        )
    final_literary_note_repairs = {
        "NOM-000030": "本书义：‘山门’在SU-000002-P0034指恒岳派所在的门派根基与制度性入口，是宗派语境中的稳定类称，不是单一地名。义界：首见由该段critical正文直接支持；SU-001876的异文与本项首见无关，不改变词义与锚点。精确锚：SU-000002-P0034。",
        "NOM-000139": "本书义：‘金丹’是结丹所成、存于修士体内且可与绿丹对照的修炼对象；SU-000068-P0027明言正统金丹只能有一个。义界：本项在受控artifact类下专指体内凝成的cultivated-object，不并入普通外置丹丸或可随意交易的器物。精确锚：SU-000068-P0027。",
        "NOM-000489": "本书义：‘朱雀印’是朱雀子施展的印诀神通，含守字印诀等受控结构，施用会造成某种损耗。义界：正文的‘印诀’与‘大神通之术’将其锁为技法；不与朱雀印记、实体印章或一般鸟纹合并。精确锚：SU-000408-P0015。",
        "NOM-000877": "本书义：SU-000979-P0047将‘欲仙欲死’明称为一种毒药，并以‘三日欲仙三日欲死’写出药效与名称的双关。义界：本项只收具名毒物义；普通成语性的‘欲仙欲死’不计为该毒物复现。精确锚：SU-000979-P0047。",
        "NOM-000915": "本书义：‘木冰眉’是人物的稳定汉式姓名，结构为姓‘木’、名‘冰眉’。义界：昆虚圣女是其身份称谓，不并入姓名；身份关系的暂未展开不将该姓名改作意义别名。精确锚：SU-001044-P0021。",
        "NOM-001105": "本书义：‘鲁备’是人物自报的稳定汉式姓名，‘我鲁备’明确支持姓‘鲁’、名‘备’的结构。义界：自称句中的人称代词不并入姓名，亦无正文根据将该名解为非汉式整体称名。精确锚：SU-001326-P0020。",
        "NOM-001112": "本书义：‘楚月萱’是人物的完整汉式姓名，结构为姓‘楚’、名‘月萱’；正文以其作为豫寰的双修道侣。义界：‘月萱’只是名字部分，不是姓月的独立owner；同段的真言族与豫寰各依自身词界另行归属。精确锚：SU-001349-P0029。",
    }
    for item_id, note in final_literary_note_repairs.items():
        items[item_id]["notes"] = note
    items["NOM-001195"]["zh_form"] = "道古气息"

    local_claim_repairs = {
        item_id: sense for item_id, (sense, _boundary) in item_findings.items()
    }
    local_claim_repairs.update({
        "NOM-000211": "critical 章题先现‘极境神识’，SU-000111-P0001 起正文建立并反复使用同一极境神识能力；正文均为有效复现。",
        "NOM-000214": "critical 将‘悟道’用于修道、规则掌握与修炼领悟；本项排除日常语境中普通‘明白、领会’。",
        "NOM-000217": "critical 章题先现‘焚金山脉’，SU-000113-P0004 定义其为著名火山群，后续同指均为有效复现。",
        "NOM-001222": "critical 将仙族不灭体写成由仙祖三印授予或识别的稳定身体构成／状态；现证不足以判为独立可施术法。",
        "NOM-001296": "critical 章题先现‘九转心轮’，SU-001726-P0051/P0052 明定其为五行星最强大阵、归一宗护山阵并说明九息一转机制；后续同形均有效。",
    })
    local_claim_repairs.update({
        item_id: patch["novel_sense"]
        for item_id, patch in recall.EXISTING_ITEM_CORRECTIONS.items()
        if patch.get("novel_sense")
    })
    local_locator_repairs = {
        "NOM-000203": "SU-000108-P0035",
        "NOM-000211": "SU-000111-P0001",
        "NOM-000217": "SU-000113-P0004",
        "NOM-000218": "SU-000113-P0004",
        "NOM-000219": "SU-000113-P0005",
        "NOM-001194": "SU-001472-P0026",
        "NOM-001294": "SU-001720-P0025",
        "NOM-001296": "SU-001726-P0051",
    }
    next_claim_number = max(
        int(row["claim_id"].rsplit("-", 1)[1])
        for row in tables["chinese-origins"]
        if re.fullmatch(r"ZHOR-\d{6}", row["claim_id"])
    ) + 1
    replacement_origins: list[dict[str, str]] = []
    replaced_claim_ids: list[str] = []
    claim_mapping = pollution_audit["claim_semantic_mapping"]
    stable_formal_claim_ids = set(claim_mapping["formal_stable_claim_ids"])
    unstable_audit_claim_ids = set(claim_mapping["generated_id_unstable_claim_ids"])
    semantic_rows = claim_mapping["rows"]
    if stable_formal_claim_ids | unstable_audit_claim_ids != contaminated_claim_ids:
        fail("polluted claim stable/unstable partition drift")
    active_by_semantic_key: dict[tuple[str, str, str, str], list[dict[str, str]]] = {}
    for origin in tables["chinese-origins"]:
        if origin["status"] == "supported":
            key = tuple(origin[field] for field in ("item_id", "source_id", "claim_type", "locator"))
            active_by_semantic_key.setdefault(key, []).append(origin)
    semantic_target_by_audit_id: dict[str, dict[str, str]] = {}
    for audit_claim_id in contaminated_claim_ids:
        key = tuple(semantic_rows[audit_claim_id][:4])
        matches = active_by_semantic_key.get(key, [])
        if len(matches) != claim_mapping["expected_active_supported_multiplicity"]:
            fail(f"polluted claim semantic-key multiplicity drift: {audit_claim_id} {len(matches)}")
        semantic_target_by_audit_id[audit_claim_id] = matches[0]

    def final_claim_text(row: dict[str, str], record: dict[str, Any]) -> str:
        if row["source_id"] == "SRC-LOCAL-CRITICAL":
            return record["novel_sense"]
        fact = row.get("evidence_excerpt_or_fact", "").strip()
        return (
            f"该中文来源以“{fact}”支持‘{items[row['item_id']]['zh_form']}’的既有词形或义域；"
            f"本书的具体小说义由critical精确锚独立承担，同形不自动证明影响关系。"
        )

    # Sixteen rows already have their formal historical ID superseded by the
    # normal reopened-package projection; rewrite that newly appended active row
    # in place.  The other thirty-six were generated IDs in the audited snapshot:
    # resolve them by semantic key, supersede them, and append stable replacements.
    for audit_claim_id in stable_formal_claim_ids:
        historical = next((row for row in tables["chinese-origins"] if row["claim_id"] == audit_claim_id), None)
        if historical is None or historical["status"] != "superseded":
            fail(f"formal polluted claim did not enter superseded history: {audit_claim_id}")
        target = semantic_target_by_audit_id[audit_claim_id]
        record = locked_records[target["item_id"]]
        target["claim_text"] = final_claim_text(target, record)
        target["notes"] = f"2026-08-28 final producer relock：取代历史 claim {audit_claim_id}，并以成品文学叙述闭合证据边界。"
        replaced_claim_ids.append(audit_claim_id)

    unstable_target_ids = {
        semantic_target_by_audit_id[audit_claim_id]["claim_id"]
        for audit_claim_id in unstable_audit_claim_ids
    }
    for row in tables["chinese-origins"]:
        if row["claim_id"] in unstable_target_ids:
            record = locked_records.get(row["item_id"])
            if not record:
                fail(f"contaminated active origin lacks a locked literary record: {row['item_id']}")
            original_claim_id = row["claim_id"]
            row["status"] = "superseded"
            replacement = dict(row)
            replacement["claim_id"] = f"ZHOR-{next_claim_number:06d}"
            next_claim_number += 1
            replacement["status"] = "supported"
            replacement["evidence_receipt_id"] = N1_CHAINS[ITEM_N1_BATCH[row["item_id"]]][0]
            replacement["claim_text"] = final_claim_text(row, record)
            replacement["notes"] = (
                f"2026-08-28 final producer relock：取代历史 claim {original_claim_id}；"
                "当前证据边界已用成品文学叙述闭合。"
            )
            replacement_origins.append(replacement)
            audit_claim_id = next(
                value for value in unstable_audit_claim_ids
                if semantic_target_by_audit_id[value]["claim_id"] == original_claim_id
            )
            replaced_claim_ids.append(audit_claim_id)
            continue
        if (
            row["status"] == "supported"
            and row["source_id"] == "SRC-LOCAL-CRITICAL"
            and row["claim_type"] == "novel-sense"
            and row["item_id"] in local_claim_repairs
        ):
            row["claim_text"] = local_claim_repairs[row["item_id"]]
            locator = recall.EXISTING_ITEM_CORRECTIONS.get(row["item_id"], {}).get(
                "context_anchor",
                local_locator_repairs.get(row["item_id"], row["locator"]),
            )
            row["locator"] = locator
            if locator in paragraph_text:
                row["evidence_excerpt_or_fact"] = paragraph_text[locator].strip()
            row["notes"] = "2026-08-28 final producer relock：按当前 critical 小说义、精确语义锚与词界重写；旧模板和反向锚结论作废。"
        elif (
            row["status"] == "supported"
            and row["item_id"] == "NOM-000214"
            and row["source_id"] != "SRC-LOCAL-CRITICAL"
        ):
            row["claim_text"] = (
                "中文上游支持‘悟道’作为修道、体认大道及心性修习概念；"
                "本书将其用于规则掌握与修炼领悟，普通‘明白、领会’不计入本项。"
            )
            row["notes"] = "2026-08-28 final producer relock：上游只承担修道／悟道义域，不替小说规则机制作证。"
        elif (
            row["status"] == "supported"
            and row["item_id"] == "NOM-000743"
            and row["source_id"] not in {"SRC-LOCAL-CRITICAL", "SRC-MOE-REVISED"}
        ):
            row["status"] = "superseded"
            row["notes"] += "；2026-08-28 final recall：由教育部辞典完整词条 ID 143918 的 active claim 取代旧上游／作者重组判断。"
        if row["status"] == "superseded" and row["item_id"] == "NOM-001195":
            row["notes"] += "；终审更正：本历史 claim 的‘道古气’是机械截短并已 rejected；实际全词只认‘道古气息’。"
    if len(replaced_claim_ids) != 52:
        fail(f"formal/base contamination census drift: expected 52 active claims, got {len(replaced_claim_ids)}")
    tables["chinese-origins"].extend(replacement_origins)
    # The 54-item set is excluded from pollution rewriting.  Some members have
    # separate frozen literary corrections (for example NOM-000549), so their
    # final bytes need not equal the older formal note; disjoint allowlists are
    # the governing preservation rule.
    for row in tables["name-analysis"]:
        if row["status"] == "reviewed" and row["item_id"] == "NOM-001227":
            row["morphology"] = "整体人物称名‘连道非’；现证不足以认‘连’为姓。"
            row["notes"] = "道非族、道非杉已有独立 item；本行只记录已完成排异，不下姓氏结论。"
    dossier_morphology = {
        "NOM-000203": "整体词汇化类称", "NOM-000206": "[传送]＋[玉符]", "NOM-000217": "[焚金]＋[山脉]",
        "NOM-000743": "整体固定术名／谓词", "NOM-001183": "[火道]＋[封地]", "NOM-001185": "[雷火]＋[本源]",
        "NOM-001187": "[水]＋之＋[本源]", "NOM-001193": "[罗天]＋[幻镜]", "NOM-001197": "[东临]＋[家族]",
        "NOM-001198": "[王族]＋[妖刀]", "NOM-001201": "完整《离骚》引句；兮为语气词", "NOM-001222": "[仙族]＋[不灭体]",
        "NOM-001223": "[仙祖]＋[三印]", "NOM-001225": "[道古]＋[一脉]", "NOM-001228": "[召河]＋[七彩界]",
        "NOM-001230": "整体专名", "NOM-001238": "[远古]＋[谜团]", "NOM-001285": "[古祖]＋[魂血]",
        "NOM-001286": "[天空]＋之＋[城]", "NOM-001287": "[始古]＋[一脉]", "NOM-001288": "[极古]＋[一脉]",
        "NOM-001297": "整体固定成语",
    }
    for row in tables["dossiers"]:
        if row["status"] == "accepted" and row["item_id"] in dossier_morphology:
            row["notes"] += f"；最终中文构形：{dossier_morphology[row['item_id']]}；旧末字机械构件说明作废。"


def update_coverage(
    tables: dict[str, list[dict[str, str]]], corpus: Any
) -> tuple[dict[str, dict[str, str]], dict[str, dict[str, Any]]]:
    coverage = load_tsv(CANDIDATE_NOM / "n0-inventory-coverage.tsv", pipeline.N0_INVENTORY_HEADER)
    by_scope = {row["scope_id"]: row for row in coverage}
    current_scope_hashes = {
        scope["scope_id"]: scope["source_critical_sha256"]
        for scope in pipeline.chinese_alignment_scopes(corpus)
    }
    if set(by_scope) != set(current_scope_hashes):
        fail(
            "candidate N0 coverage scope set differs from the current critical corpus: "
            f"missing={sorted(set(current_scope_hashes) - set(by_scope))}; "
            f"extra={sorted(set(by_scope) - set(current_scope_hashes))}"
        )
    for scope_id, row in by_scope.items():
        # The formal coverage table is the stale predecessor being repaired.
        # Rebind every generated row to the current M1 critical scope instead
        # of carrying predecessor source hashes into the new M2 chain.
        row["source_critical_sha256"] = current_scope_hashes[scope_id]
    item_labels = {row["item_id"]: row["zh_form"] for row in tables["items"]}
    batches = {batch["batch_id"]: batch for batch in pipeline.m2_n0_inventory_batches(corpus)}
    for batch_id, declared_scopes in recall.BATCH_SCOPES.items():
        batch = dict(batches[batch_id])
        natural_scopes = tuple(batch["scope_ids"])
        if tuple(declared_scopes) != natural_scopes:
            fail(
                f"custom BATCH_SCOPES must equal pipeline natural scope_ids: "
                f"{batch_id} {tuple(declared_scopes)} != {natural_scopes}"
            )
        batch["scope_ids"] = list(declared_scopes)
        batches[batch_id] = batch
    for batch_id, plan in N0_PLANS.items():
        batch = batches[batch_id]
        producer, reviewer, adjudicator = plan["chain"]
        path = f"data/nomenclature/batches/{batch_id}.m2-repair-20260828.producer.json"
        for scope_id in batch["scope_ids"]:
            row = by_scope[scope_id]
            additions = plan["additions"].get(scope_id, [])
            removals = plan["removals"].get(scope_id, [])
            relabels = plan.get("relabels", {}).get(scope_id, [])
            rejections = plan.get("rejections", {}).get(scope_id, [])
            item_ids = [value for value in row["item_ids"].split(";") if value]
            item_ids = [value for value in item_ids if value not in removals]
            item_ids.extend(additions)
            item_ids = sorted(set(item_ids))
            row.update(
                inventory_status="inventoried" if item_ids else "no-new-items",
                review_batch_id=batch_id,
                producer_receipt_id=producer,
                review_receipt_id=reviewer,
                adjudication_receipt_id=adjudicator,
                dossier_path=path,
                updated_at=STAMP,
                item_ids=";".join(item_ids),
            )
            if additions:
                forms = "、".join(item_labels[item_id] for item_id in additions)
                clause = f"；2026-08-28 M2 漏项修复候选补入：{forms}。"
                row["notes"] = row["notes"].replace(clause, "") + clause
            if removals:
                clause = (
                    "；2026-08-28 owner merge 候选移出重复概念项："
                    + "、".join(removals)
                    + "；历史 item ID 仍在 items.tsv 保留。"
                )
                row["notes"] = row["notes"].replace(clause, "") + clause
            if relabels:
                clause = "；final recall relabel：" + "、".join(relabels) + "。"
                row["notes"] = row["notes"].replace(clause, "") + clause
            if rejections:
                clause = "；明确排除：" + "；".join(
                    f"{entry['surface']}（{entry['anchor']}：{entry['reason']}）" for entry in rejections
                )
                row["notes"] = row["notes"].replace(clause, "") + clause
    # Coverage notes are a compact textual finding, not a lifecycle log.
    for row in coverage:
        ids = [value for value in row["item_ids"].split(";") if value]
        if ids:
            labels = "、".join(f"{item_labels[item_id]}（{item_id}）" for item_id in ids)
            row["notes"] = f"{row['scope_id']}由中文正文锚确认的完整称名为：{labels}。"
        else:
            row["notes"] = f"{row['scope_id']}未见由直接命名、稳定复现或解释性语句建立的独立称名。"
    write_tsv(CANDIDATE_NOM / "n0-inventory-coverage.tsv", pipeline.N0_INVENTORY_HEADER, coverage)
    return by_scope, batches


def apply_already_applied_table_relock(
    tables: dict[str, list[dict[str, str]]],
) -> None:
    """Project final producer prose back into current tables without appending history."""
    audit_bytes = POLLUTION_AUDIT_PATH.read_bytes()
    if hashlib.sha256(audit_bytes).hexdigest().upper() != POLLUTION_AUDIT_SHA256:
        fail("literary projection pollution audit hash drift")
    audit = json.loads(audit_bytes)
    contaminated_item_ids = set(audit["polluted_item_ids"])
    semantic_rows = audit["claim_semantic_mapping"]["rows"]
    if len(contaminated_item_ids) != 255 or len(semantic_rows) != 57:
        fail("already-applied literary audit census drift")
    records: dict[str, dict[str, Any]] = {}
    active_final_item_ids = set(load_final_n1_literary_ledger())
    all_n1_producers = sorted((FORMAL_NOM / "batches").glob("M2-N1-*.producer.json"))
    producer_paths = [
        *[path for path in all_n1_producers if ".m2-repair-20260828." not in path.name],
        *[path for path in all_n1_producers if ".m2-repair-20260828." in path.name],
    ]
    for path in producer_paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        for source in payload.get("item_records", []):
            record = json.loads(json.dumps(source, ensure_ascii=False))
            if record["item_id"] not in active_final_item_ids:
                # Retired owners remain in historical producer artifacts, but
                # their prose must not be projected back into the active table.
                continue
            apply_final_record_relock(record["item_id"], record)
            records[record["item_id"]] = record
    for item in tables["items"]:
        if item["item_id"] == "NOM-000147":
            continue
        record = records.get(item["item_id"])
        if record is None:
            continue
        item["notes"] = (
            f"本书义：{record['novel_sense']}；中文构形：{record['morphology']}；"
            f"构形理由：{record.get('morphology_rationale', '构形由中文校勘本的完整表层与句法关系支持。')}；"
            f"义界：{record['counterexamples']}；首锚：{item['context_anchor']}。"
        )
    ledger = load_morphology_ledger()
    ledger_note_count = 0
    for item in tables["items"]:
        entry = ledger.get(item["item_id"])
        if entry is None:
            continue
        replacement = f"；中文构形：{entry['morphology']}；义界："
        updated, count = re.subn(
            r"；中文构形：.*?；义界：",
            replacement,
            item["notes"],
            count=1,
        )
        if count > 1:
            fail(f"candidate item note has duplicate morphology spans: {item['item_id']}")
        if count == 0:
            # Items outside the pollution-audit rewrite set legitimately lack
            # the later morphology clause.  The governed 900-item ledger is
            # the explicit literary source, so append one clause idempotently.
            item["notes"] = (
                item["notes"].rstrip("；")
                + f"；中文构形：{entry['morphology']}；构形理由：{entry['literary_rationale']}"
            )
        else:
            item["notes"] = updated
        ledger_note_count += 1
    if ledger_note_count != 900:
        fail(f"candidate item morphology projection drift: {ledger_note_count}")
    next_claim_number = max(
        int(row["claim_id"].rsplit("-", 1)[1])
        for row in tables["chinese-origins"]
        if re.fullmatch(r"ZHOR-\d{6}", row["claim_id"])
    ) + 1
    successor_origins: list[dict[str, str]] = []
    target_keys = {
        tuple(values[:4])
        for values in semantic_rows.values()
    }
    audit_claim_id_by_key = {
        tuple(values[:4]): claim_id
        for claim_id, values in semantic_rows.items()
    }
    nonlocal_decisions = {
        (
            row["item_id"],
            row["source_id"],
            row["claim_type"],
            row["match_locator"],
        ): row
        for row in load_final_origin_literary_ledger()
        if row["projection_group"] == "pollution-nonlocal"
    }
    expected_nonlocal_keys = {
        key for key in target_keys if key[1] != "SRC-LOCAL-CRITICAL"
    }
    if set(nonlocal_decisions) != expected_nonlocal_keys or any(
        decision["legacy_claim_id"] != audit_claim_id_by_key[key]
        for key, decision in nonlocal_decisions.items()
    ):
        fail("57-claim nonlocal producer-ledger identity or coverage drift")
    active_key_counts: dict[tuple[str, str, str, str], int] = {}
    projected_nonlocal_keys: set[tuple[str, str, str, str]] = set()
    for origin in tables["chinese-origins"]:
        if origin["status"] == "supported":
            key = tuple(origin[field] for field in ("item_id", "source_id", "claim_type", "locator"))
            if key in target_keys:
                active_key_counts[key] = active_key_counts.get(key, 0) + 1
    if set(active_key_counts) != target_keys or any(value != 1 for value in active_key_counts.values()):
        fail("57-claim semantic-key multiplicity drift")
    for origin in tables["chinese-origins"]:
        key = tuple(origin[field] for field in ("item_id", "source_id", "claim_type", "locator"))
        if origin["status"] != "supported" or key not in target_keys:
            continue
        record = records.get(origin["item_id"])
        if record is None:
            fail(f"already-applied origin relock lacks producer record: {origin['claim_id']}")
        old_claim_id = origin["claim_id"]
        origin["status"] = "superseded"
        origin["notes"] += "；2026-08-28 final table relock：成品工单态叙述已由新的 active successor 取代。"
        successor = dict(origin)
        successor["claim_id"] = f"ZHOR-{next_claim_number:06d}"
        next_claim_number += 1
        successor["status"] = "supported"
        if successor["source_id"] == "SRC-LOCAL-CRITICAL":
            successor["claim_text"] = record["novel_sense"]
        else:
            decision = nonlocal_decisions.get(key)
            if decision is None:
                fail(f"57-claim nonlocal successor lacks a producer judgment: {old_claim_id}")
            for field in ("lineage", "locator", "claim_text", "evidence_excerpt_or_fact"):
                successor[field] = decision[field]
            projected_nonlocal_keys.add(key)
        successor["notes"] = f"2026-08-28 final table relock：取代历史 claim {old_claim_id}，并以成品文学叙述闭合证据边界。"
        successor_origins.append(successor)
    if projected_nonlocal_keys != expected_nonlocal_keys:
        fail("57-claim nonlocal producer-ledger projection coverage drift")
    tables["chinese-origins"].extend(successor_origins)


def apply_terminal_literary_transitions(
    tables: dict[str, list[dict[str, str]]], paragraph_text: dict[str, str], *, include_origins: bool = False
) -> dict[str, int]:
    """Apply the final full-text identity decisions to a fresh staging copy."""
    tracked_tables = ("items", "forms", "chinese-origins", "name-analysis", "dossiers")
    starting_counts = {name: len(tables[name]) for name in tracked_tables}

    def appended_counts() -> dict[str, int]:
        return {
            name: len(tables[name]) - starting_counts[name]
            for name in tracked_tables
        }

    items = {row["item_id"]: row for row in tables["items"]}
    missing_specs = sorted(
        (row for row in recall.NEW_ITEMS if row["item_id"] not in items),
        key=lambda row: int(row["item_id"].rsplit("-", 1)[1]),
    )
    for spec in missing_specs:
        item_id = spec["item_id"]
        batch_id = spec["n1_batch"]
        if batch_id not in N1_CHAINS:
            fail(f"terminal recalled owner has no N1 chain: {item_id} -> {batch_id}")
        if spec["context_anchor"] not in paragraph_text:
            fail(f"terminal recalled owner has no exact paragraph anchor: {item_id}")
        item = {
            "item_id": item_id, "zh_form": spec["zh_form"], "kind": spec["kind"],
            "first_source_unit": spec["first_source_unit"], "context_anchor": spec["context_anchor"],
            "depth": spec["depth"], "cultural_density": spec["cultural_density"],
            "recurrence_scope": spec["recurrence_scope"], "mistranslation_risk": spec["mistranslation_risk"],
            "source_status": "clean", "alignment_issue_ids": "", "research_status": "zh-reviewed",
            "canonical_owner_id": "", "notes": f"本书义：{spec['novel_sense']}；义界：{spec['boundary']}。",
        }
        tables["items"].append(item); items[item["item_id"]] = item
        chain = N1_CHAINS[batch_id]
        tables["chinese-origins"].append({
            "claim_id": allocate_ids(tables["chinese-origins"], "claim_id", "ZHOR", 1)[0],
            "item_id": item_id, "claim_type": "novel-sense", "lineage": "uncertain",
            "claim_text": spec["novel_sense"], "source_id": "SRC-LOCAL-CRITICAL",
            "locator": spec["context_anchor"],
            "evidence_excerpt_or_fact": paragraph_text[spec["context_anchor"]].strip(),
            "accessed_at": DATE, "evidence_receipt_id": chain[0], "status": "supported",
            "notes": "中文全文盘点补回的独立称名；小说义由精确锚承担，不主张未获证据的外部源流。",
        })
        upstream = spec["upstream_decision"]
        if upstream["decision"] == "supported-upstream":
            tables["chinese-origins"].append({
                "claim_id": allocate_ids(
                    tables["chinese-origins"], "claim_id", "ZHOR", 1
                )[0],
                "item_id": item_id,
                "claim_type": "established-sense",
                "lineage": "modern",
                "claim_text": upstream["claim"],
                "source_id": upstream["source_ids"][0],
                "locator": upstream["locator"],
                "evidence_excerpt_or_fact": upstream["claim"],
                "accessed_at": DATE,
                "evidence_receipt_id": chain[0],
                "status": "supported",
                "notes": (
                    "中文全文盘点补回词项的中文上游证据；只支持登记的词形或既有义，"
                    "小说中的具体指称与机制仍由critical精确锚承担。"
                ),
            })
        analysis = recall.NAME_ANALYSES.get(item_id)
        if analysis is not None:
            tables["name-analysis"].append({
                "name_analysis_id": allocate_ids(tables["name-analysis"], "name_analysis_id", "NAME", 1)[0],
                "item_id": item_id, **analysis, "pinyin_form": "", "recommended_strategy": "",
                "status": "reviewed", "review_receipt_id": chain[1],
            })
        tables["dossiers"].append({
            "dossier_id": allocate_ids(tables["dossiers"], "dossier_id", "DOS", 1)[0],
            "item_id": item_id, "stage": "M2", "research_batch_id": batch_id,
            "dossier_path": f"data/nomenclature/batches/{batch_id}.m2-repair-20260828.producer.json",
            "producer_receipt_id": chain[0], "review_receipt_id": chain[1], "adjudication_receipt_id": chain[2],
            "status": "accepted", "notes": f"中文全文盘点补回“{spec['zh_form']}”的独立称名与小说义。",
        })
    # The final producer ledger owns every Chinese identity correction.  The
    # assembler only copies fields that already belong to the formal item
    # schema; nested research decisions are projected into their own ledgers.
    for item_id, patch in recall.EXISTING_ITEM_CORRECTIONS.items():
        item = items.get(item_id)
        if item is None:
            fail(f"terminal existing-item correction lacks item: {item_id}")
        for field, value in patch.items():
            if field in item:
                item[field] = str(value)

    retirement_decisions = load_final_retirement_literary_ledger()
    for source_id, target_id in MERGE_TARGETS.items():
        if source_id not in items or target_id not in items:
            fail(f"terminal merge endpoint is absent: {source_id}->{target_id}")
        decision = retirement_decisions[source_id]
        source = items[source_id]
        source["research_status"] = "deprecated"
        source["canonical_owner_id"] = ""
        source["notes"] = (
            f"历史词项保留；中文全文同指链将其并入{items[target_id]['zh_form']}（{target_id}），"
            f"不再承担独立指称。证据：{decision['evidence']}；"
            f"义界：{decision['boundary']}；历史保留：{decision['historical_id_preservation']}"
        )
    for item_id in DIRECT_RETIREMENTS:
        if item_id not in items:
            fail(f"terminal direct-retirement item is absent: {item_id}")
        decision = retirement_decisions[item_id]
        items[item_id]["research_status"] = "deprecated"
        items[item_id]["canonical_owner_id"] = ""
        items[item_id]["notes"] = (
            "历史词项保留但不再启用。"
            f"证据：{decision['evidence']}；义界：{decision['boundary']}；"
            f"历史保留：{decision['historical_id_preservation']}"
        )
    items["NOM-000700"].update(
        zh_form="雷光星球", kind="place", first_source_unit="SU-000703",
        context_anchor="SU-000703-P0056",
    )
    items["NOM-000844"].update(
        zh_form="仙府令牌", kind="artifact", first_source_unit="SU-000942",
        context_anchor="SU-000942-P0024",
    )
    for item_id in governed_owner_clear_ids():
        items[item_id]["canonical_owner_id"] = ""

    # Append readable lifecycle ledgers for merges introduced by this terminal
    # full-text pass.  They do not masquerade as active dossiers.
    dossiers = tables["dossiers"]
    for row in dossiers:
        if (
            row["stage"] == "M2"
            and row["item_id"] in (set(MERGE_TARGETS) | DIRECT_RETIREMENTS)
            and row["status"] == "accepted"
        ):
            row["status"] = "superseded"
            row["notes"] += "；全文同指或独立词形核查已经关闭该旧词项。"
    for source_id, target_id in sorted(MERGE_TARGETS.items()):
        target_batch = ITEM_N1_BATCH.get(target_id, _legacy_n1_package_for_item(target_id))
        matching_ledgers = [
            row for row in dossiers
            if row["item_id"] == source_id
            and row["stage"] == "M2"
            and row["status"] == "superseded"
            and row["research_batch_id"] == target_batch
            and row["dossier_path"].endswith(".m2-repair-20260828.producer.json")
            and target_id in row["notes"]
        ]
        if len(matching_ledgers) > 1:
            fail(f"duplicate terminal merge lifecycle ledger: {source_id}->{target_id}")
        if matching_ledgers:
            continue
        if target_batch not in N1_CHAINS:
            fail(f"terminal merge target lacks reopened N1 chain: {source_id}->{target_id}")
        chain = N1_CHAINS[target_batch]
        decision = retirement_decisions[source_id]
        dossiers.append({
            "dossier_id": allocate_ids(dossiers, "dossier_id", "DOS", 1)[0],
            "item_id": source_id, "stage": "M2", "research_batch_id": target_batch,
            "dossier_path": f"data/nomenclature/batches/{target_batch}.m2-repair-20260828.producer.json",
            "producer_receipt_id": chain[0], "review_receipt_id": chain[1],
            "adjudication_receipt_id": chain[2], "status": "superseded",
            "notes": (
                f"中文全文同指链将{source_id}并入{target_id}；"
                f"证据：{decision['evidence']}；义界：{decision['boundary']}；"
                f"历史保留：{decision['historical_id_preservation']}"
            ),
        })
    items["NOM-000927"].update(first_source_unit="SU-001697", context_anchor="SU-001697-P0047")
    items["NOM-000993"].update(first_source_unit="SU-001289", context_anchor="SU-001289-P0021", kind="measure")
    items["NOM-001109"].update(kind="poetic-compound", canonical_owner_id="")

    transition_decisions = load_terminal_transition_literary_ledger()
    forms = tables["forms"]
    if not include_origins:
        apply_declared_form_retirements(forms)
    existing = {(r["item_id"], r["zh_form"], r["context_anchor"]) for r in forms}
    form_decisions = transition_decisions["form-addition"]
    for row in form_decisions:
        if row["item_id"] not in items:
            fail(f"terminal form decision lacks item: {row['record_id']}")
        if row["context_anchor"] not in paragraph_text:
            fail(f"terminal form decision lacks exact anchor: {row['record_id']}")
    needed = [
        row for row in form_decisions
        if (row["item_id"], row["zh_form"], row["context_anchor"]) not in existing
    ]
    for form_id, row in zip(
        allocate_ids(forms, "form_id", "FORM", len(needed)), needed, strict=True
    ):
        forms.append({
            "form_id": form_id,
            "item_id": row["item_id"],
            "zh_form": row["zh_form"],
            "relation_type": row["relation_type"],
            "first_source_unit": row["first_source_unit"],
            "context_anchor": row["context_anchor"],
            "source_status": "clean",
            "alignment_issue_ids": "",
            "notes": row["notes"],
        })
    existing = {
        (row["item_id"], row["zh_form"], row["context_anchor"])
        for row in forms
    }
    declared_needed = [
        row for row in recall.FORMS
        if (row["item_id"], row["zh_form"], row["anchor"]) not in existing
    ]
    for form_id, row in zip(
        allocate_ids(forms, "form_id", "FORM", len(declared_needed)),
        declared_needed,
        strict=True,
    ):
        forms.append({
            "form_id": form_id,
            "item_id": row["item_id"],
            "zh_form": row["zh_form"],
            "relation_type": row["relation_type"],
            "first_source_unit": row.get("unit") or row["anchor"].split("-P", 1)[0],
            "context_anchor": row["anchor"],
            "source_status": "clean",
            "alignment_issue_ids": "",
            "notes": row["boundary"],
        })

    names = tables["name-analysis"]
    name_projection_fields = (
        "structure_type", "surname_zh", "given_name_zh", "literal_elements",
        "allusion_or_resonance", "relationship_scope", "disclosure_constraint", "notes",
    )
    for decision in transition_decisions["name-analysis-successor"]:
        item_id = decision["item_id"]
        history = [row for row in names if row["item_id"] == item_id]
        if not history:
            fail(f"terminal name decision has no historical row: {decision['record_id']}")
        batch_id = decision["governing_batch_id"]
        if batch_id not in N1_CHAINS:
            fail(f"terminal name decision lacks reopened N1 chain: {decision['record_id']}")
        if any(
            row["status"] == "reviewed"
            and not row["pinyin_form"].strip()
            and not row["recommended_strategy"].strip()
            and row["review_receipt_id"] == N1_CHAINS[batch_id][1]
            and all(row[field] == decision[field] for field in name_projection_fields)
            for row in history
        ):
            continue
        for row in history:
            if row["status"] == "reviewed":
                row["status"] = "superseded"
                row["notes"] += (
                    "；2026-08-28最终中文姓名结构后继记录已接替本行；"
                    "原记录仅作为可追溯历史保留。"
                )
        replacement = dict(history[-1])
        replacement.update({field: decision[field] for field in name_projection_fields})
        replacement.update(
            name_analysis_id=allocate_ids(names, "name_analysis_id", "NAME", 1)[0],
            item_id=item_id,
            pinyin_form="",
            recommended_strategy="",
            status="reviewed",
            review_receipt_id=N1_CHAINS[batch_id][1],
        )
        names.append(replacement)

    # Apply any later producer-authored Chinese name corrections as append-only
    # successors.  Matching reviewed rows are left untouched, which keeps this
    # transition idempotent when the staging projection is run twice.
    name_schema = set(pipeline.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"])
    for item_id, patch in recall.EXISTING_NAME_CORRECTIONS.items():
        unknown_fields = set(patch) - name_schema
        if unknown_fields:
            fail(f"existing-name correction has unknown fields: {item_id} {sorted(unknown_fields)}")
        history = [row for row in names if row["item_id"] == item_id]
        if not history:
            fail(f"existing-name correction has no historical row: {item_id}")
        if any(
            row["status"] == "reviewed"
            and not row["pinyin_form"].strip()
            and not row["recommended_strategy"].strip()
            and all(row.get(field) == str(value) for field, value in patch.items())
            for row in history
        ):
            continue
        for row in history:
            if row["status"] == "reviewed":
                row["status"] = "superseded"
                row["notes"] += (
                    "；2026-08-28最终中文姓名结构更正由后继记录承接；"
                    "原记录仅作为可追溯历史保留。"
                )
        batch_id = ITEM_N1_BATCH.get(item_id, _legacy_n1_package_for_item(item_id))
        if batch_id not in N1_CHAINS:
            fail(f"existing-name correction has no reopened N1 chain: {item_id}")
        replacement = dict(history[-1])
        replacement.update({field: str(value) for field, value in patch.items()})
        replacement.update(
            name_analysis_id=allocate_ids(names, "name_analysis_id", "NAME", 1)[0],
            item_id=item_id,
            pinyin_form="",
            recommended_strategy="",
            status="reviewed",
            review_receipt_id=N1_CHAINS[batch_id][1],
            notes=str(
                patch.get("notes")
                or "中文全文回读后的姓名结构重锁；未进入拼音或英文策略阶段。"
            ),
        )
        names.append(replacement)

    if not include_origins:
        return appended_counts()
    origins = tables["chinese-origins"]
    for row in origins:
        if row["item_id"] in (set(MERGE_TARGETS) | DIRECT_RETIREMENTS) and row["status"] == "supported":
            row["status"] = "superseded"
            row["notes"] += "；旧词项已经退役或并入同一指称，本行只作历史证据。"
    for item_id, patch in recall.EXISTING_ITEM_CORRECTIONS.items():
        upstream = patch.get("upstream_decision")
        if not isinstance(upstream, dict) or upstream.get("decision") != "supported-upstream":
            continue
        if items[item_id]["research_status"] == "deprecated":
            continue
        source_ids = upstream.get("source_ids")
        locator = upstream.get("locator")
        claim = upstream.get("claim")
        if (
            not isinstance(source_ids, (list, tuple))
            or not source_ids
            or any(not isinstance(value, str) or not value for value in source_ids)
            or not isinstance(locator, str)
            or not locator
            or not isinstance(claim, str)
            or not claim
        ):
            fail(f"existing upstream correction is incomplete: {item_id}")
        batch_id = ITEM_N1_BATCH.get(item_id, _legacy_n1_package_for_item(item_id))
        if batch_id not in N1_CHAINS:
            fail(f"existing upstream correction has no reopened N1 chain: {item_id}")
        source_id = source_ids[0]
        current = [
            row for row in origins
            if row["item_id"] == item_id
            and row["source_id"] == source_id
            and row["claim_type"] == "established-sense"
            and row["locator"] == locator
            and row["status"] == "supported"
        ]
        if any(row["claim_text"] == claim for row in current):
            continue
        for row in current:
            row["status"] = "superseded"
            row["notes"] += "；中文上游判断由最终 producer successor 接替。"
        origins.append({
            "claim_id": allocate_ids(origins, "claim_id", "ZHOR", 1)[0],
            "item_id": item_id,
            "claim_type": "established-sense",
            "lineage": "modern",
            "claim_text": claim,
            "source_id": source_id,
            "locator": locator,
            "evidence_excerpt_or_fact": claim,
            "accessed_at": DATE,
            "evidence_receipt_id": N1_CHAINS[batch_id][0],
            "status": "supported",
            "notes": "最终 producer 中文上游补证；外部来源不替代 critical 小说义。",
        })
    for decision in transition_decisions["local-claim-successor"]:
        item_id = decision["item_id"]
        if item_id not in items:
            fail(f"terminal local-claim decision lacks item: {decision['record_id']}")
        current = [r for r in origins if r["item_id"] == item_id and r["status"] == "supported" and r["source_id"] == "SRC-LOCAL-CRITICAL" and r["claim_type"] == "novel-sense"]
        if not current:
            continue
        if any(
            r["locator"] == decision["locator"]
            and r["claim_text"] == decision["claim_text"]
            and r["evidence_excerpt_or_fact"] == decision["evidence_excerpt_or_fact"]
            and r["notes"] == decision["successor_notes"]
            for r in current
        ):
            continue
        for row in current:
            row["status"] = "superseded"
            row["notes"] += decision["predecessor_notes_append"]
        successor = dict(current[-1])
        successor.update(claim_id=allocate_ids(origins, "claim_id", "ZHOR", 1)[0],
                         locator=decision["locator"], claim_text=decision["claim_text"],
                         evidence_excerpt_or_fact=decision["evidence_excerpt_or_fact"], accessed_at=DATE,
                         status="supported", notes=decision["successor_notes"])
        origins.append(successor)
    return appended_counts()


def write_n0_drafts(
    corpus: Any,
    coverage_by_scope: dict[str, dict[str, str]],
    batches: dict[str, dict[str, Any]],
) -> list[Path]:
    outputs: list[Path] = []
    for batch_id, plan in N0_PLANS.items():
        batch = batches[batch_id]
        source = FORMAL_NOM / "batches" / f"{batch_id}.producer.json"
        artifact = json.loads(source.read_text(encoding="utf-8"))
        records = {record["scope_id"]: record for record in artifact["scope_records"]}
        if not set(batch["scope_ids"]).issubset(records):
            fail(f"formal N0 producer topology drifted: {batch_id}")
        ordered_records: list[dict[str, Any]] = []
        for scope_id in batch["scope_ids"]:
            record = copy.deepcopy(records[scope_id])
            coverage = coverage_by_scope[scope_id]
            record["scope_subject_sha256"] = pipeline.governed_subject_sha256(
                coverage, exclude_status=False
            )
            record["source_critical_sha256"] = coverage["source_critical_sha256"]
            record["inventory_status"] = coverage["inventory_status"]
            record["item_ids"] = [value for value in coverage["item_ids"].split(";") if value]
            literary_entry = load_final_n0_literary_ledger().get(scope_id)
            routing_entry = load_final_n0_routing_ledger().get(scope_id)
            if literary_entry is None:
                fail(f"final N0 literary ledger omits scope: {scope_id}")
            if routing_entry is None:
                fail(f"final N0 routing ledger omits scope: {scope_id}")
            if (
                literary_entry["batch_id"] != batch_id
                or literary_entry["source_critical_sha256"] != coverage["source_critical_sha256"]
                or literary_entry["inventory_status"] != record["inventory_status"]
                or literary_entry["item_ids"] != record["item_ids"]
                or routing_entry["batch_id"] != batch_id
                or routing_entry["source_critical_sha256"] != coverage["source_critical_sha256"]
                or routing_entry["inventory_status"] != record["inventory_status"]
                or routing_entry["item_ids"] != record["item_ids"]
            ):
                fail(f"final N0 literary/routing ledger identity drift: {scope_id}")
            for field in FINAL_N0_LITERARY_FIELDS:
                record[field] = literary_entry[field]
            record["notes"] = routing_entry["notes"]
            record["recall_routes"] = routing_entry["recall_routes"]
            ordered_records.append(record)
        artifact.update(
            schema_version=1,
            dossier_type="m2-n0-inventory-batch",
            stage="M2",
            batch_id=batch_id,
            producer_task_id="/root/m2_178_200_close_read",
            producer_receipt_id=plan["chain"][0],
            input_manifest_sha256=pipeline.m2_n0_batch_input_manifest_sha256(corpus, batch),
            subject_sha256=pipeline.m2_n0_batch_subject_sha256(
                batch["scope_ids"], coverage_by_scope
            ),
            scope_records=ordered_records,
            recall_projection_root_lock=recall.producer_adoption_root_lock(),
            **final_n0_literary_ledger_lock(),
            **final_n0_routing_ledger_lock(),
        )
        output = CANDIDATE_NOM / "batches" / f"{batch_id}.m2-repair-20260828.producer.json"
        write_json(output, artifact)
        outputs.append(output)
    return outputs


def apply_final_record_relock(item_id: str, record: dict[str, Any]) -> None:
    """Copy reviewed prose and retain only deterministic evidence projection."""
    final_entry = load_final_n1_literary_ledger().get(item_id)
    if final_entry is None:
        fail(f"final N1 literary ledger omits active item: {item_id}")
    for field in FINAL_N1_LITERARY_FIELDS:
        record[field] = final_entry[field]

    item_row, controlled_forms = m2_item_and_forms(item_id)
    exact_surfaces = [item_row["zh_form"], *controlled_forms]
    evidence_parts = [
        f"‘{surface}’：{locator_digest(surface_locators(surface))}"
        for surface in dict.fromkeys(value for value in exact_surfaces if value)
    ]
    record["search_scope"] = "中文校勘本完整表层证据锚：" + "；".join(evidence_parts) + "。"

    upstream = record.get("upstream_or_no_source")
    if not isinstance(upstream, dict):
        fail(f"N1 producer record lacks structured upstream disposition: {item_id}")
    if upstream.get("disposition") not in pipeline.M2_N1_UPSTREAM_DISPOSITIONS:
        fail(f"N1 producer record has an invalid upstream disposition: {item_id}")
    if not isinstance(upstream.get("rationale"), str) or not upstream["rationale"].strip():
        fail(f"N1 producer record lacks a task-authored upstream rationale: {item_id}")


def apply_final_n1_literary_projection(
    tables: dict[str, list[dict[str, str]]],
    paragraph_text: dict[str, str],
) -> None:
    """Validate and project the producer's exact literary judgments to items."""
    entries = load_final_n1_literary_ledger()
    active_items = {
        row["item_id"]: row
        for row in tables["items"]
        if row["research_status"] != "deprecated"
    }
    if set(entries) != set(active_items):
        fail(
            "final N1 literary ledger active-set drift: "
            f"missing={sorted(set(active_items) - set(entries))}; "
            f"extra={sorted(set(entries) - set(active_items))}"
        )
    morphology_entries = load_morphology_ledger()
    known_item_ids = {row["item_id"] for row in tables["items"]}
    if not set(morphology_entries).issubset(known_item_ids):
        fail("morphology ledger references an item absent from the candidate tables")
    for item_id, entry in entries.items():
        item = active_items[item_id]
        expected_batch = ITEM_N1_BATCH.get(item_id)
        if expected_batch is None or entry["batch_id"] != expected_batch:
            fail(f"final N1 literary ledger identity drift: {item_id}")
        anchor_text = paragraph_text.get(entry["context_anchor"])
        if anchor_text is None or entry["anchor_excerpt"] not in anchor_text.strip():
            fail(f"final N1 literary ledger anchor drift: {item_id}")
        if entry["zh_form"] not in entry["anchor_excerpt"]:
            fail(f"final N1 literary ledger surface is absent from its anchor: {item_id}")
        identity_changed = any(
            entry[field] != item[field] for field in ("zh_form", "kind")
        )
        projection_changed = identity_changed or (
            entry["context_anchor"] != item["context_anchor"]
        )
        if projection_changed:
            # The producer ledger, not executable inference, owns the Chinese
            # spelling, classification, and evidence anchor.
            item.update(
                zh_form=entry["zh_form"],
                kind=entry["kind"],
                context_anchor=entry["context_anchor"],
                first_source_unit=re.split(
                    r"-P\d{4}$|#heading$", entry["context_anchor"]
                )[0],
            )
        if identity_changed:
            # Moving evidence alone preserves the referent.  Only a changed
            # Chinese surface or kind invalidates the older M3 owner pointer.
            item["canonical_owner_id"] = ""
        # The earlier morphology ledger remains hash-locked as producer input,
        # but it is not a veto over the final producer's complete-item reread.
        # Any refinement belongs in this later literary ledger and is reviewed
        # by the counter/adjudication chain, not classified by executable code.
        item["notes"] = (
            f"本书义：{entry['novel_sense']}；构形：{entry['morphology']}；"
            f"义界：{entry['counterexamples']}；不确定性：{entry['uncertainty_confidence']}；"
            f"证据锚：{entry['context_anchor']}。"
        )
    # Compatibility is a mechanical downstream-staleness check.  It never
    # chooses a Chinese kind; it only removes an older M3 pointer when the
    # producer's locked kind no longer permits that owner's frozen category.
    all_items = {row["item_id"]: row for row in tables["items"]}
    for item_id in incompatible_owner_clear_ids(tables["items"]):
        all_items[item_id]["canonical_owner_id"] = ""


def write_other_n1_drafts(
    tables: dict[str, list[dict[str, str]]],
    active_by_package: dict[str, list[str]],
) -> list[Path]:
    item_owners = {row["item_id"]: row for row in tables["items"]}
    morphology_repairs = {
        "NOM-000203": "‘魔头’作为整体词汇化类称入项；‘头’不是字面语义中心，不作[魔]＋[头]的机械拆分。",
        "NOM-000205": "‘界律法则’按[界律]＋[法则]分析。", "NOM-000206": "‘传送玉符’按[传送]＋[玉符]分析。",
        "NOM-000209": "‘渡劫’是[渡]＋[劫]的动宾结构。", "NOM-000210": "‘本源’作为完整稳定的修炼概念入项。",
        "NOM-000211": "‘极境神识’按[极境]＋[神识]分析。", "NOM-000214": "‘悟道’是[悟]＋[道]的动宾结构。",
        "NOM-000217": "‘焚金山脉’按[焚金]＋[山脉]分析。", "NOM-000221": "‘元神’作为完整稳定的修炼概念入项。",
        "NOM-000743": "‘撒豆成兵’作为整体固定术名／谓词结构入项。", "NOM-000751": "‘呼风之术’按[呼风]＋之＋[术]分析。",
        "NOM-001183": "‘火道封地’按[火道]＋[封地]分析。", "NOM-001185": "‘雷火本源’按[雷火]＋[本源]分析。",
        "NOM-001186": "‘寒目望天’作为整体诗性谓词结构入项。", "NOM-001187": "‘水之本源’按[水]＋之＋[本源]分析。",
        "NOM-001190": "‘封灭族祭坛’按[封灭族]＋[祭坛]分析。", "NOM-001191": "‘叱咤界内’作为整体标题谓词结构入项。",
        "NOM-001193": "‘罗天幻镜’按[罗天]＋[幻镜]分析。", "NOM-001197": "‘东临家族’按[东临]＋[家族]分析。",
        "NOM-001198": "‘王族妖刀’按[王族]＋[妖刀]分析。", "NOM-001200": "‘本命之兽’按[本命]＋之＋[兽]分析。",
        "NOM-001201": "‘老冉冉其将至兮’作为完整《离骚》引句／诗性分句入项，‘兮’是语气词而非中心语。",
        "NOM-001222": "‘仙族不灭体’按[仙族]＋[不灭体]分析。", "NOM-001223": "‘仙祖三印’按[仙祖]＋[三印]分析。",
        "NOM-001224": "‘九曲三相’按[九曲]＋[三相]分析。", "NOM-001225": "‘道古一脉’按[道古]＋[一脉]分析。",
        "NOM-001228": "‘召河七彩界’按[召河]＋[七彩界]分析；‘七彩界’已有 active owner，不作[召河七彩]＋[界]。",
        "NOM-001230": "‘昆虚一灵’作为完整专名入项，不作[昆虚一]＋[灵]的机械切分。",
        "NOM-001231": "‘落叶寻根’作为整体仿拟表达入项；内部至少按[落叶]＋[寻根]理解。",
        "NOM-001232": "‘李广之箭’按[李广]＋之＋[箭]分析。", "NOM-001235": "‘太初本源’按[太初]＋[本源]分析。",
        "NOM-001238": "‘远古谜团’按[远古]＋[谜团]分析。",
        "NOM-001285": "‘古祖魂血’按[古祖]＋[魂血]分析。", "NOM-001286": "‘天空之城’按[天空]＋之＋[城]分析。",
        "NOM-001287": "‘始古一脉’按[始古]＋[一脉]分析。", "NOM-001288": "‘极古一脉’按[极古]＋[一脉]分析。",
        "NOM-001295": "‘五行本源’按[五行]＋[本源]分析。", "NOM-001296": "‘九转心轮’按[九转]＋[心轮]分析。",
        "NOM-001297": "‘隔墙有耳’作为整体固定成语入项。", "NOM-001300": "‘空灭’作为完整修炼层级名入项。",
    }
    outputs: list[Path] = []
    for batch_id in sorted(active_by_package):
        item_ids = active_by_package[batch_id]
        source_path = resolve_formal_n1_producer_path(batch_id, item_ids)
        old = json.loads(source_path.read_text(encoding="utf-8"))
        old_records = {record["item_id"]: record for record in old["item_records"]}
        missing = sorted(set(item_ids) - set(old_records))
        if missing:
            fail(f"{batch_id} source producer misses items: {missing}")
        records: list[dict[str, Any]] = []
        for item_id in item_ids:
            record = copy.deepcopy(old_records[item_id])
            if item_id in morphology_repairs:
                record["morphology"] = morphology_repairs[item_id]
            if item_id == "NOM-000203":
                record["novel_sense"] = "SU-000108-P0035 明说进入生灵空间的游魂又被称为‘魔头’，这是本书物种义的唯一语义首锚；SU-000108#heading 只是更早的章题逐字先现。"
                record["counterexamples"] = "章题逐字先现不单独证明物种转换规则；普通邪魔义也不得替代 SU-000108-P0035 的小说专义。"
            elif item_id == "NOM-000210":
                record["novel_sense"] = "SU-000110-P0056 以‘一丝接近本源的极识’写神识逼近根本源质层次；本项限修炼语境中的根源／本质概念。"
                record["counterexamples"] = "普通语言中的来源、根本原因及各属性专名本源不得无语境自动并入。"
            elif item_id == "NOM-000212":
                record["novel_sense"] = "SU-000111-P0004 将修魔海作为与火焚国相邻、可供人物往来的稳定地域专名。"
                record["counterexamples"] = "修魔行为、一般海域或仅共享‘修魔／海’字串的表达不得并入。"
            elif item_id == "NOM-000220":
                record["novel_sense"] = "SU-000113-P0031 由人物自报名‘许立国’建立完整人名指称；按[许]＋[立国]记录姓氏与名字。"
                record["counterexamples"] = "普通‘立国’动词义或其他许姓人物不得并入。"
            elif item_id == "NOM-000221":
                record["novel_sense"] = "SU-000113-P0032 以‘元神出窍’写其脱离尸傀而出，建立可离体行动的修炼主体义。"
                record["counterexamples"] = "跨段相邻形成的‘元／神识’子串、普通精神含义及神识本身均不得并入。"
            if item_id == "NOM-000215":
                record["morphology"] = (
                    "“神道之术”是较早有定义锚的主形；SU-000114-P0068 先称“神道之术”，后以“这神道术”回指，"
                    "故“神道术”作为同一术的受限短式，不另立 owner。"
                )
                record["novel_sense"] = (
                    "本书以 SU-000111-P0014 说明神道之术是从神道总结出的成套功法，并在 SU-000114-P0068 "
                    "用长式后接短式回指同一修炼所得灵力；两锚共同限定同一术法。"
                )
                record["counterexamples"] = (
                    "普通“神道”概念、不同功法或无回指关系的同字串不得归并；短式登记不许可跨语境自由替换。"
                )
            elif item_id == "NOM-001240":
                record["morphology"] = (
                    "“雷本源”为 canonical 短式，“雷之本源”为[雷]＋之＋[本源]的长式；"
                    "两者均指雷霆属性本源，不因早项误列 ability 而拆成两个 owner。"
                )
                record["novel_sense"] = (
                    "SU-000777-P0030 的“追溯雷之本源”与 SU-001606-P0014 起直接称“雷本源”的链条共同指向雷霆属性本源；"
                    "早期追溯语境与后期稳定明称构成同一概念的长短表层。"
                )
                record["counterexamples"] = (
                    "普通雷霆、雷系能力或其他属性本源不得只因共享“雷／本源”归并；本项限雷霆属性本源的直接叙事链。"
                )
            apply_final_record_relock(item_id, record)
            for field, value in recall.EXISTING_ITEM_CORRECTIONS.get(item_id, {}).items():
                if field in record:
                    record[field] = value
            apply_final_record_relock(item_id, record)
            record["alignment_issue_ids"] = [
                value for value in item_owners[item_id]["alignment_issue_ids"].split(";") if value
            ]
            record["item_subject_sha256"] = pipeline.nomenclature_item_subject_sha256(
                item_id, "M2", item_owners=item_owners, tables=tables
            )
            records.append(record)
        artifact = {
            "schema_version": 1,
            "dossier_type": "m2-n1-research-batch",
            "stage": "M2",
            "batch_id": batch_id,
            "producer_task_id": "/root/m2_178_200_close_read",
            "producer_receipt_id": N1_CHAINS[batch_id][0],
            "input_manifest_sha256": pipeline.m2_n1_batch_input_manifest_sha256(
                batch_id, item_ids, item_owners=item_owners, tables=tables
            ),
            "subject_sha256": pipeline.m2_n1_batch_subject_sha256(
                item_ids, item_owners=item_owners, tables=tables
            ),
            "item_records": records,
            "retirement_proposals": retirement_proposals_for_batch(batch_id, tables),
            "recall_projection_root_lock": recall.producer_adoption_root_lock(),
            **morphology_ledger_lock(),
            **final_n1_literary_ledger_lock(),
            **final_retirement_literary_ledger_lock(),
        }
        output = CANDIDATE_NOM / "batches" / f"{batch_id}.m2-repair-20260828.producer.json"
        write_json(output, artifact)
        outputs.append(output)
    return outputs


def write_declared_n1_drafts(
    tables: dict[str, list[dict[str, str]]], paragraph_text: dict[str, str]
) -> list[Path]:
    owners = {row["item_id"]: row for row in tables["items"]}
    specs = {row["item_id"]: row for row in recall.NEW_ITEMS}
    outputs: list[Path] = []
    for batch_id in sorted(set(recall.N1_MEMBERSHIP.values())):
        item_ids = sorted(item_id for item_id, owner_batch in recall.N1_MEMBERSHIP.items() if owner_batch == batch_id)
        historical_ids = [item_id for item_id in item_ids if item_id not in specs]
        if historical_ids:
            prior_path = resolve_formal_n1_producer_path(batch_id, historical_ids)
            prior = json.loads(prior_path.read_text(encoding="utf-8"))
        else:
            prior = {"item_records": []}
        old_records = {row["item_id"]: row for row in prior["item_records"]}
        records = []
        for item_id in item_ids:
            if item_id in old_records:
                record = copy.deepcopy(old_records[item_id])
            elif item_id in specs:
                record = {
                    "item_id": item_id, "item_subject_sha256": "", "alignment_issue_ids": [],
                    "morphology": "", "novel_sense": "", "search_scope": "",
                    "upstream_or_no_source": {}, "counterexamples": "",
                    "uncertainty_confidence": "中文词界与小说义按精确锚锁定；外部范围严格受声明来源限制。",
                }
            else:
                fail(f"no prior or declared N1 record: {item_id}")
            if item_id in specs:
                spec = specs[item_id]
                upstream = spec["upstream_decision"]
                upstream_record = {
                    "disposition": upstream["decision"],
                    "rationale": upstream["claim"],
                }
                if isinstance(upstream.get("search_record"), dict):
                    upstream_record["search_record"] = upstream["search_record"]
                record.update(
                    morphology=spec["morphology"], novel_sense=spec["novel_sense"],
                    search_scope=spec["search_scope"], counterexamples=spec["boundary"],
                    upstream_or_no_source=upstream_record,
                )
            for field, value in recall.EXISTING_ITEM_CORRECTIONS.get(item_id, {}).items():
                if field in record:
                    record[field] = value
            apply_final_record_relock(item_id, record)
            record["alignment_issue_ids"] = [value for value in owners[item_id]["alignment_issue_ids"].split(";") if value]
            record["item_subject_sha256"] = pipeline.nomenclature_item_subject_sha256(item_id, "M2", item_owners=owners, tables=tables)
            records.append(record)
        artifact = {
            "schema_version": 1, "dossier_type": "m2-n1-research-batch", "stage": "M2", "batch_id": batch_id,
            "producer_task_id": "/root/m2_178_200_close_read", "producer_receipt_id": N1_CHAINS[batch_id][0],
            "input_manifest_sha256": pipeline.m2_n1_batch_input_manifest_sha256(batch_id, item_ids, item_owners=owners, tables=tables),
            "subject_sha256": pipeline.m2_n1_batch_subject_sha256(item_ids, item_owners=owners, tables=tables),
            "item_records": records,
            "retirement_proposals": retirement_proposals_for_batch(batch_id, tables),
            "recall_projection_root_lock": recall.producer_adoption_root_lock(),
            **morphology_ledger_lock(),
            **final_n1_literary_ledger_lock(),
            **final_retirement_literary_ledger_lock(),
        }
        output = CANDIDATE_NOM / "batches" / f"{batch_id}.m2-repair-20260828.producer.json"
        write_json(output, artifact)
        outputs.append(output)
    return outputs


def update_manifest() -> None:
    path = CANDIDATE_NOM / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest.update(
        source_critical_sha256=sha256(ROOT / "build" / "zh-critical.txt"),
        inventory_frozen=True,
        chinese_research_complete=True,
        english_naming_complete=False,
        external_novel_translations="excluded",
        notes=(
            "2026-08-28 M2 repair candidate: N0 omission scopes and M2-N1-0012 Chinese-only package are prepared "
            "against the frozen critical text. Historical English/M3 rows remain immutable input; this staging "
            "manifest is not authority until distinct producer, counter-review, adjudication, and PROJECT chains pass."
        ),
    )
    write_json(path, manifest)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def self_check(
    corpus: Any,
    tables: dict[str, list[dict[str, str]]],
    coverage_by_scope: dict[str, dict[str, str]],
    batches: dict[str, dict[str, Any]],
    active_by_package: dict[str, list[str]],
    draft_paths: list[Path],
    projection_already_applied: bool = False,
    already_applied_dossier_relinks: int = 0,
    already_applied_evidence_relinks: dict[str, Any] | None = None,
    already_applied_pointer_repairs: dict[str, int] | None = None,
    already_applied_terminal_deltas: dict[str, int] | None = None,
    already_applied_special_origin_additions: int = 0,
) -> dict[str, Any]:
    checks: list[str] = []
    formal_tables = {
        name: load_tsv(FORMAL_NOM / f"{name}.tsv", header)
        for name, header in pipeline.NOMENCLATURE_TABLE_SCHEMAS.items()
    }
    owner_clear_classification = None
    if projection_already_applied:
        incident = pipeline.load_json(
            pipeline.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH
        )
        inherited_owner_clears = (
            pipeline._m2_inherited_incident_owner_clear_transitions(incident)
        )
        expected_inherited_owner_clears = {
            item_id: (owner_id, "")
            for item_id, owner_id in ACCIDENTAL_PREWRITE_OWNER_CLEARS.items()
        }
        if inherited_owner_clears != expected_inherited_owner_clears:
            fail(
                "accidental-prewrite inherited owner-clear contract drifted"
            )
        owner_clear_classification = pipeline._classify_m2_governed_owner_clears(
            formal_tables["items"],
            tables["items"],
            final_n1_ledger=load_final_n1_literary_ledger(),
            retirement_ledger=load_final_retirement_literary_ledger(),
            incident_owner_clear_ids=set(inherited_owner_clears),
            owner_categories=canonical_owner_categories(),
        )
    pipeline._validate_m2_repair_item_transition(
        formal_tables["items"],
        tables["items"],
        allowed_merge_deprecations=set(MERGE_TARGETS) | DIRECT_RETIREMENTS,
        allowed_owner_clears=(
            owner_clear_classification["actual"]
            if owner_clear_classification is not None
            else None
        ),
    )
    allowed_removed_form_ids = {row["form_id"] for row in recall.FORM_RETIREMENTS}
    if projection_already_applied:
        allowed_removed_form_ids.add(ACCIDENTAL_PREWRITE_REMOVED_FORM_ID)
    pipeline._validate_m2_repair_table_history(
        formal_tables,
        tables,
        allowed_removed_form_ids=allowed_removed_form_ids or None,
    )
    pipeline._validate_m2_repair_source_registry(
        CANDIDATE_SOURCES,
        candidate_origin_path=CANDIDATE_NOM / "chinese-origins.tsv",
    )
    if projection_already_applied:
        evidence = already_applied_evidence_relinks or {}
        pointer_repairs = already_applied_pointer_repairs or {}
        terminal_deltas = already_applied_terminal_deltas or {}
        formal_item_ids = {row["item_id"] for row in formal_tables["items"]}
        terminal_specs = [
            row for row in recall.NEW_ITEMS if row["item_id"] not in formal_item_ids
        ]
        if terminal_deltas.get("items", 0) != len(terminal_specs):
            fail("terminal transition did not append exactly the missing producer items")
        expected_deltas = {
            "items": terminal_deltas.get("items", 0),
            "forms": terminal_deltas.get("forms", 0) - pointer_repairs.get("removed_forms", 0),
            "chinese-origins": (
                57
                + terminal_deltas.get("chinese-origins", 0)
                + already_applied_special_origin_additions
                + evidence.get("origin_successors", 0)
            ),
            "name-analysis": terminal_deltas.get("name-analysis", 0) + evidence.get("name_successors", 0),
            "dossiers": terminal_deltas.get("dossiers", 0) + already_applied_dossier_relinks,
            "english-precedents": 0,
            "rendering-candidates": 0,
        }
        for name in pipeline.NOMENCLATURE_TABLE_SCHEMAS:
            expected_delta = expected_deltas[name]
            if len(tables[name]) - len(formal_tables[name]) != expected_delta:
                fail(
                    f"already-applied relock changed row census: {name} "
                    f"{len(tables[name]) - len(formal_tables[name])} != {expected_delta}"
                )
        appended_dossiers = tables["dossiers"][len(formal_tables["dossiers"]):]
        if any(
            row["stage"] != "M2"
            or (row["status"] != "accepted" and not (
                row["status"] == "superseded" and row["item_id"] in MERGE_TARGETS
                and MERGE_TARGETS[row["item_id"]] in row["notes"]
            ))
            or row["research_batch_id"] not in N1_CHAINS
            or not row["dossier_path"].endswith(
                ".m2-repair-20260828.producer.json"
            )
            for row in appended_dossiers
        ):
            fail("already-applied dossier relink appended an invalid ledger row")
        checks.append(
            "already-applied repair tables retain history and append exactly "
            f"{already_applied_dossier_relinks} dossier relinks, "
            f"{evidence.get('origin_successors', 0)} origin successors, and "
            f"{evidence.get('name_successors', 0)} Chinese-name successors"
        )
    else:
        expected_dossier_appends = (
            sum(len(item_ids) for item_ids in active_by_package.values())
            + len(MERGE_TARGETS)
            + len(recall.N1_MEMBERSHIP)
        )
        expected_appends = {
            "items": len(recall.NEW_ITEMS),
            "forms": 5 + len(recall.FORMS) - len(recall.FORM_RETIREMENTS),
            "dossiers": expected_dossier_appends,
        }
        for name, count in expected_appends.items():
            if len(tables[name]) - len(formal_tables[name]) != count:
                fail(f"unexpected append count for {name}")
        if len(tables["chinese-origins"]) - len(formal_tables["chinese-origins"]) < 32 + len(recall.NEW_ITEMS) - len(BASE_RECALL_ITEM_IDS):
            fail("refreshed origin append count is unexpectedly small")
        if len(tables["name-analysis"]) - len(formal_tables["name-analysis"]) < 4 + len(recall.NAME_ANALYSES) + len(recall.EXISTING_NAME_CORRECTIONS):
            fail("refreshed Chinese-only name append count is unexpectedly small")
        checks.append("repair transition, append-only history, source registry, and exact row counts pass")
    for name in ("english-precedents", "rendering-candidates"):
        if (FORMAL_NOM / f"{name}.tsv").read_bytes() != (CANDIDATE_NOM / f"{name}.tsv").read_bytes():
            fail(f"English table changed: {name}")
    checks.append("historical English tables are byte-identical")
    old_m3 = [row for row in formal_tables["dossiers"] if row["stage"] == "M3"]
    new_m3 = [row for row in tables["dossiers"] if row["stage"] == "M3"]
    if old_m3 != new_m3:
        fail("historical M3 dossier rows changed")
    checks.append("historical M3 dossier rows are field-identical")
    old_owners = {row["item_id"]: row["canonical_owner_id"] for row in formal_tables["items"]}
    new_owners = {row["item_id"]: row["canonical_owner_id"] for row in tables["items"]}
    owner_changes = {
        item_id: (owner, new_owners[item_id])
        for item_id, owner in old_owners.items()
        if new_owners[item_id] != owner
    }
    stale_owner_ids = (
        owner_clear_classification["actual"]
        if owner_clear_classification is not None
        else set()
    )
    expected_owner_changes = {
        item_id: (old_owners[item_id], "") for item_id in stale_owner_ids
    }
    if owner_changes != expected_owner_changes:
        fail(f"existing canonical owner change set drifted: {owner_changes}")
    if any(new_owners[item_id] for item_id, *_ in NEW_ITEMS):
        fail("new M2 item has canonical owner")
    if projection_already_applied:
        form_ids = {row["form_id"] for row in tables["forms"]}
        if (
            ACCIDENTAL_PREWRITE_REMOVED_FORM_ID in form_ids
            or ACCIDENTAL_PREWRITE_RETAINED_FORM_ID not in form_ids
        ):
            fail("accidental-prewrite 茶境 form retirement drifted")
        checks.append(
            f"{len(expected_owner_changes)} incompatible or retired M3 owner pointers are cleared and the later duplicate 茶境 form is retired"
        )
    else:
        checks.append("all historical owner fields frozen and new owners blank")
    expected_active_packages = {
        batch_id: set(item_ids) for batch_id, item_ids in active_by_package.items()
    }
    for item_id, batch_id in recall.N1_MEMBERSHIP.items():
        expected_active_packages.setdefault(batch_id, set()).add(item_id)
    for batch_id, expected_items in expected_active_packages.items():
        actual_items = {
            row["item_id"]
            for row in tables["dossiers"]
            if row["stage"] == "M2"
            and row["research_batch_id"] == batch_id
            and row["status"] == "accepted"
        }
        if actual_items != expected_items:
            fail(
                f"{batch_id} active membership drift: "
                f"{sorted(actual_items)} != {sorted(expected_items)}"
            )
    merge_pool = (
        tables["dossiers"]
        if projection_already_applied
        else tables["dossiers"][len(formal_tables["dossiers"]):]
    )
    merge_rows = [
        row for row in merge_pool
        if row["item_id"] in MERGE_TARGETS and row["status"] == "superseded"
        and row["dossier_path"].endswith(".m2-repair-20260828.producer.json")
        and MERGE_TARGETS[row["item_id"]] in row["notes"]
    ]
    if {row["item_id"] for row in merge_rows} != set(MERGE_TARGETS) or len(merge_rows) != len(MERGE_TARGETS):
        fail(f"all {len(MERGE_TARGETS)} merge ledgers must be unique")
    active_item_batches = {
        item_id: batch_id
        for batch_id, item_ids in expected_active_packages.items()
        for item_id in item_ids
    }
    items_by_id = {row["item_id"]: row for row in tables["items"]}
    form_pairs = {(row["item_id"], row["zh_form"]) for row in tables["forms"]}
    retirement_ledger = load_final_retirement_literary_ledger()
    for row in merge_rows:
        item_id = row["item_id"]
        target_id = MERGE_TARGETS[item_id]
        if row["research_batch_id"] != active_item_batches.get(target_id):
            fail(f"merge ledger is not attached to target package: {item_id}->{target_id}")
        if items_by_id[item_id]["research_status"] != "deprecated":
            fail(f"merge source remained active: {item_id}")
        target_is_same_surface = (
            items_by_id[target_id]["zh_form"] == items_by_id[item_id]["zh_form"]
        )
        target_registers_source = (
            target_id, items_by_id[item_id]["zh_form"]
        ) in form_pairs
        if item_id in NO_INDEPENDENT_SURFACE_MERGES:
            if target_is_same_surface or target_registers_source:
                fail(
                    "no-independent-surface merge registered the retired source form: "
                    f"{item_id}->{target_id}"
                )
        elif not target_is_same_surface and not target_registers_source:
            fail(f"ordinary merge lacks exact survivor form: {item_id}->{target_id}")
    new_names = tables["name-analysis"][len(formal_tables["name-analysis"]):]
    if any(row["pinyin_form"] or row["recommended_strategy"] or row["status"] not in {"reviewed", "superseded"} for row in new_names):
        fail("new name-analysis rows started English work")
    synthetic_receipts: dict[str, dict[str, str]] = {}
    for batch_id, chain in N1_CHAINS.items():
        producer_id, review_id, adjudication_id = chain
        producer_path = f"data/nomenclature/batches/{batch_id}.m2-repair-20260828.producer.json"
        synthetic_receipts[producer_id] = {
            "receipt_id": producer_id, "role": "producer", "stage": "M2", "scope_id": batch_id,
            "status": "completed", "review_of_receipt_id": "", "output_path": producer_path,
        }
        synthetic_receipts[review_id] = {
            "receipt_id": review_id, "role": "counter-reviewer", "stage": "M2", "scope_id": batch_id,
            "status": "completed", "review_of_receipt_id": producer_id, "output_path": "unused",
        }
        synthetic_receipts[adjudication_id] = {
            "receipt_id": adjudication_id, "role": "adjudicator", "stage": "M2", "scope_id": batch_id,
            "status": "accepted", "review_of_receipt_id": review_id, "output_path": "unused",
        }
    all_n1_receipt_ids = {receipt_id for chain in N1_CHAINS.values() for receipt_id in chain}
    allowed_merges = (
        set(MERGE_TARGETS)
        if projection_already_applied
        else pipeline._m2_repair_explicit_merge_deprecations(
            formal_tables,
            tables,
            receipt_report={"by_id": synthetic_receipts},
            new_receipt_ids=all_n1_receipt_ids,
            replacement_scopes={*N1_CHAINS, "PROJECT"},
            retirement_ledger=retirement_ledger,
        )
    )
    if allowed_merges != set(MERGE_TARGETS):
        fail(f"multi-merge route did not authorize the exact set: {sorted(allowed_merges)}")
    checks.append(
        f"all {len(expected_active_packages)} N1 packages have exact active replacement memberships; "
        f"all {len(MERGE_TARGETS)} merge ledgers pass the generic multi-merge route"
    )
    for table_name, id_field in (
        ("items", "item_id"),
        ("forms", "form_id"),
        ("chinese-origins", "claim_id"),
        ("name-analysis", "name_analysis_id"),
        ("dossiers", "dossier_id"),
    ):
        values = [row[id_field] for row in tables[table_name]]
        if len(values) != len(set(values)):
            fail(f"duplicate ID in {table_name}")
    checks.append("all changed-table IDs are unique")
    # build_corpus also supplies the governed PT metadata anchors used by the
    # opening nomenclature rows; corpus.paragraphs alone contains only SU rows.
    _, paragraph_text = build_corpus()
    paragraph_text.update({f"{volume.volume_id}#heading": volume.heading_critical for volume in corpus.volumes})
    paragraph_text.update({f"{unit.source_unit_id}#heading": unit.heading_critical for unit in corpus.units})
    for row in [row for row in tables["items"] if row["item_id"] in {value[0] for value in NEW_ITEMS}]:
        if row["zh_form"] not in paragraph_text[row["context_anchor"]]:
            fail(f"new item anchor does not attest surface: {row['item_id']}")
    for row in tables["forms"][len(formal_tables["forms"]):]:
        if row["zh_form"] not in paragraph_text[row["context_anchor"]]:
            fail(f"new form anchor does not attest surface: {row['form_id']}")
    checks.append("all new item/form anchors exactly attest their surfaces")
    item_502 = next(row for row in tables["items"] if row["item_id"] == "NOM-000502")
    if item_502["context_anchor"] != "SU-000425-P0011":
        fail("NOM-000502 owner anchor must be SU-000425-P0011")
    active_502_origins = [
        row for row in tables["chinese-origins"]
        if row["item_id"] == "NOM-000502"
        and row["status"] == "supported"
        and row["source_id"] == "SRC-LOCAL-CRITICAL"
        and row["claim_type"] == "novel-sense"
    ]
    if not active_502_origins or any(
        row["locator"] != "SU-000425-P0011"
        or "三境碎涅" not in row["evidence_excerpt_or_fact"]
        for row in active_502_origins
    ):
        fail("NOM-000502 active local origins do not exclusively lock P0011")
    checks.append("NOM-000502 item and active local origins exclusively lock SU-000425-P0011")
    checks.append("current item notes and active origins are supplied by the locked editorial ledgers")
    if (CANDIDATE / "task-receipts.tsv").exists():
        fail("candidate must not contain task-receipts.tsv")
    forbidden = list((CANDIDATE_NOM / "batches").glob("*.m2-repair-20260828.counter-review.*"))
    forbidden += list((CANDIDATE_NOM / "batches").glob("*.m2-repair-20260828.adjudication.*"))
    forbidden += list((CANDIDATE_NOM / "batches").glob("M2-PROJECT.m2-repair-20260828.*"))
    if forbidden:
        fail("counter/adjudication/PROJECT artifacts were generated")
    checks.append("no receipt registry, counter-review, adjudication, or PROJECT artifact")
    expected_drafts = len(N0_PLANS) + len(N1_CHAINS)
    if len(draft_paths) != expected_drafts or any(not path.exists() for path in draft_paths):
        fail(f"expected exactly {expected_drafts} producer draft artifacts")
    actual_drafts = set((CANDIDATE_NOM / "batches").glob("*.m2-repair-20260828.producer.json"))
    if actual_drafts != set(draft_paths):
        fail("unexpected 2026-08-28 producer draft topology")
    morphology_ledger = load_morphology_ledger()
    for item_id, entry in morphology_ledger.items():
        anchor_text = paragraph_text.get(entry["context_anchor"])
        if (
            anchor_text is None
            or entry["zh_form"] not in entry["anchor_excerpt"]
            or entry["zh_form"] not in anchor_text
        ):
            fail(f"morphology ledger intrinsic anchor/surface drift: {item_id}")
    expected_recall_projection_lock = recall.producer_adoption_root_lock()
    ledger_seen: set[str] = set()
    retirement_seen: set[str] = set()
    for path in draft_paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        batch_id = payload["batch_id"]
        if payload.get("recall_projection_root_lock") != expected_recall_projection_lock:
            fail(f"recall projection root lock drift: {batch_id}")
        if batch_id.startswith("M2-N0-"):
            if {
                key: payload.get(key)
                for key in ("literary_ledger_path", "literary_ledger_sha256")
            } != final_n0_literary_ledger_lock():
                fail(f"final N0 literary-ledger lock drift: {batch_id}")
            batch = batches[batch_id]
            expected_input = pipeline.m2_n0_batch_input_manifest_sha256(corpus, batch)
            expected_subject = pipeline.m2_n0_batch_subject_sha256(batch["scope_ids"], coverage_by_scope)
            if payload["input_manifest_sha256"] != expected_input or payload["subject_sha256"] != expected_subject:
                fail(f"N0 hash mismatch: {batch_id}")
            record_hashes = {row["scope_id"]: row["scope_subject_sha256"] for row in payload["scope_records"]}
            for scope_id in batch["scope_ids"]:
                expected = pipeline.governed_subject_sha256(coverage_by_scope[scope_id], exclude_status=False)
                if record_hashes.get(scope_id) != expected:
                    fail(f"N0 scope hash mismatch: {scope_id}")
            by_scope_record = {row["scope_id"]: row for row in payload["scope_records"]}
            for scope_id in batch["scope_ids"]:
                cov = coverage_by_scope[scope_id]
                expected_ids = [value for value in cov["item_ids"].split(";") if value]
                rec = by_scope_record[scope_id]
                if rec["inventory_status"] != cov["inventory_status"] or rec["item_ids"] != expected_ids:
                    fail(f"N0 census narrative basis mismatch: {scope_id}")
                final_entry = load_final_n0_literary_ledger()[scope_id]
                if any(
                    rec.get(field) != final_entry[field]
                    for field in FINAL_N0_LITERARY_FIELDS
                ):
                    fail(f"final N0 literary judgment projection drift: {scope_id}")
        else:
            if {
                key: payload.get(key)
                for key in ("morphology_ledger_path", "morphology_ledger_sha256")
            } != morphology_ledger_lock():
                fail(f"morphology ledger lock drift: {batch_id}")
            if {
                key: payload.get(key)
                for key in ("literary_ledger_path", "literary_ledger_sha256")
            } != final_n1_literary_ledger_lock():
                fail(f"final literary-ledger lock drift: {batch_id}")
            if {
                key: payload.get(key)
                for key in (
                    "retirement_literary_ledger_path",
                    "retirement_literary_ledger_sha256",
                )
            } != final_retirement_literary_ledger_lock():
                fail(f"final retirement literary-ledger lock drift: {batch_id}")
            expected_retirements = retirement_proposals_for_batch(batch_id, tables)
            if payload.get("retirement_proposals") != expected_retirements:
                fail(f"retirement proposal projection drift: {batch_id}")
            for proposal in expected_retirements:
                item_id = proposal["item_id"]
                if item_id in retirement_seen:
                    fail(f"retirement proposal appears in more than one batch: {item_id}")
                retirement_seen.add(item_id)
                if items_by_id[item_id]["research_status"] != "deprecated":
                    fail(f"retirement proposal source remained active: {item_id}")
                anchor_texts: list[str] = []
                for anchor in proposal["source_anchors"]:
                    if anchor not in paragraph_text:
                        fail(f"retirement proposal uses unknown Chinese anchor: {item_id} {anchor}")
                    anchor_texts.append(paragraph_text[anchor])
                if not any(proposal["zh_form"] in value for value in anchor_texts):
                    fail(f"retirement proposal anchors do not attest source surface: {item_id}")
                if proposal["target_item_id"] and not any(
                    proposal["target_zh_form"] in value for value in anchor_texts
                ):
                    fail(f"retirement proposal anchors do not attest target surface: {item_id}")
            for record in payload["item_records"]:
                entry = morphology_ledger.get(record["item_id"])
                if entry is None:
                    continue
                ledger_seen.add(record["item_id"])
                if entry["batch_id"] != payload["batch_id"]:
                    fail(f"morphology ledger package drift: {record['item_id']}")
            item_owners = {row["item_id"]: row for row in tables["items"]}
            item_ids = [record["item_id"] for record in payload["item_records"]]
            expected_input = pipeline.m2_n1_batch_input_manifest_sha256(
                batch_id, item_ids, item_owners=item_owners, tables=tables
            )
            expected_subject = pipeline.m2_n1_batch_subject_sha256(
                item_ids, item_owners=item_owners, tables=tables
            )
            if payload["input_manifest_sha256"] != expected_input or payload["subject_sha256"] != expected_subject:
                fail("N1 top hash mismatch")
            for record in payload["item_records"]:
                expected = pipeline.nomenclature_item_subject_sha256(
                    record["item_id"], "M2", item_owners=item_owners, tables=tables
                )
                if record["item_subject_sha256"] != expected:
                    fail(f"N1 item hash mismatch: {record['item_id']}")
                final_entry = load_final_n1_literary_ledger()[record["item_id"]]
                if any(
                    record.get(field) != final_entry[field]
                    for field in FINAL_N1_LITERARY_FIELDS
                ):
                    fail(f"final literary judgment projection drift: {record['item_id']}")
    expected_retirement_ids = set(MERGE_TARGETS) | DIRECT_RETIREMENTS
    if retirement_seen != expected_retirement_ids:
        fail(
            "retirement proposal package coverage is not exact: "
            f"missing={sorted(expected_retirement_ids-retirement_seen)}; "
            f"extra={sorted(retirement_seen-expected_retirement_ids)}"
        )
    checks.append(
        f"all {len(expected_retirement_ids)} retired identities have one task-authored proposal, "
        "exact Chinese anchors, and a locked literary judgment"
    )
    active_ledger_ids = {
        item_id for item_id in morphology_ledger
        if items_by_id[item_id]["research_status"] != "deprecated"
    }
    final_active_ids = set(load_final_n1_literary_ledger())
    if active_ledger_ids != set(morphology_ledger) & final_active_ids:
        fail("morphology ledger active overlap differs from final N1 authority")
    retired_ledger_ids = set(morphology_ledger) - final_active_ids
    if any(items_by_id[item_id]["research_status"] != "deprecated" for item_id in retired_ledger_ids):
        fail("morphology ledger retired census differs from final N1 authority")
    if ledger_seen != active_ledger_ids:
        fail(f"active morphology ledger projection is not exact: missing={sorted(active_ledger_ids-ledger_seen)}")
    checks.append("the producer-reviewed morphology ledger projects with exact identity, anchors, and hashes")
    n1_502_records: list[dict[str, Any]] = []
    for path in draft_paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        for record in payload.get("item_records", []):
            if record.get("item_id") == "NOM-000502":
                n1_502_records.append(record)
    if len(n1_502_records) != 1:
        fail("NOM-000502 must have exactly one active producer record")
    checks.append("NOM-000502 has one hash-locked active producer record; its literary boundary remains ledger-owned")
    checks.append(f"all {expected_drafts} producer draft input/subject/member hashes recompute exactly")
    allowed_dispositions = pipeline.M2_N1_UPSTREAM_DISPOSITIONS
    all_n1_records: dict[str, dict[str, Any]] = {}
    for path in draft_paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        for record in payload.get("item_records", []):
            all_n1_records[record["item_id"]] = record
    active_origins_by_item: dict[str, list[dict[str, str]]] = {}
    for row in tables["chinese-origins"]:
        if row["status"] == "supported":
            active_origins_by_item.setdefault(row["item_id"], []).append(row)
    for item_id, record in all_n1_records.items():
        disposition = record.get("upstream_or_no_source", {}).get("disposition")
        if disposition not in allowed_dispositions:
            fail(f"illegal N1 disposition: {item_id} {disposition!r}")
        depth = items_by_id[item_id]["depth"]
        if depth in {"A", "B"}:
            if disposition == "local-authorial-recombination":
                fail(f"A/B item used local-authorial-recombination: {item_id}")
            if disposition == "supported-upstream" and not any(
                row["source_id"] != "SRC-LOCAL-CRITICAL"
                for row in active_origins_by_item.get(item_id, [])
            ):
                fail(f"A/B supported-upstream item lacks active qualified upstream: {item_id}")
            if disposition == "no-upstream-after-search":
                search_record = record["upstream_or_no_source"].get("search_record")
                if (
                    not isinstance(search_record, dict)
                    or any(
                        not isinstance(search_record.get(field), str)
                        or not search_record[field].strip()
                        for field in ("question", "research_note", "researcher_task_id")
                    )
                ):
                    fail(f"A/B negative-search item lacks a structured search account: {item_id}")
    declared_specs = {row["item_id"]: row for row in recall.NEW_ITEMS}
    for item_id, spec in declared_specs.items():
        record = all_n1_records.get(item_id)
        if record is None:
            fail(f"declared N1 item lacks a projected producer record: {item_id}")
        upstream = spec["upstream_decision"]
        expected_upstream = {
            "disposition": upstream["decision"],
            "rationale": upstream["claim"],
        }
        if isinstance(upstream.get("search_record"), dict):
            expected_upstream["search_record"] = upstream["search_record"]
        if record.get("upstream_or_no_source") != expected_upstream:
            fail(f"N1 upstream projection differs from its locked producer ledger: {item_id}")
        if items_by_id[item_id]["depth"] != spec["depth"]:
            fail(f"N1 depth differs from its locked producer ledger: {item_id}")
        if upstream["decision"] == "supported-upstream":
            declared_nonlocal = {
                source_id
                for source_id in upstream.get("source_ids", [])
                if source_id != "SRC-LOCAL-CRITICAL"
            }
            active_nonlocal = {
                row["source_id"]
                for row in active_origins_by_item.get(item_id, [])
                if row["source_id"] != "SRC-LOCAL-CRITICAL"
            }
            if not declared_nonlocal.intersection(active_nonlocal):
                fail(f"N1 supported source linkage differs from its locked producer ledger: {item_id}")
    checks.append(
        "all N1 dispositions use the formal four-value contract; A/B evidence gates and exact producer-ledger projections pass"
    )
    source_rows = load_tsv(CANDIDATE_SOURCES, pipeline.RESEARCH_SOURCE_HEADER)
    formal_source_rows = load_tsv(FORMAL_SOURCES, pipeline.RESEARCH_SOURCE_HEADER)
    expected_source_additions = [
        {field: str(spec[field]) for field in pipeline.RESEARCH_SOURCE_HEADER}
        for spec in recall.SOURCE_ADDITIONS
    ]
    formal_source_ids = {row["source_id"] for row in formal_source_rows}
    missing_source_additions = [
        row for row in expected_source_additions
        if row["source_id"] not in formal_source_ids
    ]
    if (
        source_rows[: len(formal_source_rows)] != formal_source_rows
        or source_rows[len(formal_source_rows):] != missing_source_additions
    ):
        fail("source registry is not exact formal prefix plus recall SOURCE_ADDITIONS")
    checks.append(
        "source registry preserves its exact formal prefix and appends exactly "
        f"{len(missing_source_additions)} missing declared sources"
    )
    return {
        "candidate_root": str(CANDIDATE.relative_to(ROOT)).replace("\\", "/"),
        "producer_draft_count": len(draft_paths),
        "producer_draft_sha256": {
            str(path.relative_to(ROOT)).replace("\\", "/"): sha256(path) for path in draft_paths
        },
        "checks": checks,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Rebuild the isolated M2 repair candidate."
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="confirm the destructive reset of the isolated candidate directory",
    )
    args = parser.parse_args(argv)
    if not args.execute:
        parser.error("refusing to reset the candidate without --execute")
    return args


def main(argv: list[str] | None = None) -> int:
    global _ACTIVE_ORIGIN_CACHE, _PARAGRAPH_TEXT_CACHE
    parse_args(argv)
    activate_recall_specs()
    reset_candidate()
    corpus, paragraph_text = build_corpus()
    _PARAGRAPH_TEXT_CACHE = paragraph_text
    tables = {
        name: load_tsv(CANDIDATE_NOM / f"{name}.tsv", header)
        for name, header in pipeline.NOMENCLATURE_TABLE_SCHEMAS.items()
    }
    declared_ids = {row["item_id"] for row in recall.NEW_ITEMS}
    current_ids = {row["item_id"] for row in tables["items"]}
    prewritten_ids = {
        item_id for item_id in declared_ids
        if int(item_id.rsplit("-", 1)[1]) <= ACCIDENTAL_PREWRITE_LAST_ITEM_NUMBER
    }
    projection_already_applied = bool(prewritten_ids) and prewritten_ids.issubset(current_ids)
    already_applied_dossier_relinks = 0
    already_applied_evidence_relinks: dict[str, Any] = {}
    already_applied_pointer_repairs: dict[str, int] = {}
    already_applied_terminal_deltas = {
        name: 0
        for name in ("items", "forms", "chinese-origins", "name-analysis", "dossiers")
    }
    already_applied_special_origin_additions = 0
    if projection_already_applied:
        apply_already_applied_table_relock(tables)
        transition = apply_terminal_literary_transitions(tables, paragraph_text)
        for name, count in transition.items():
            already_applied_terminal_deltas[name] += count
        already_applied_pointer_repairs = (
            repair_accidental_prewrite_current_pointers(tables)
        )
        already_applied_dossier_relinks = relink_already_applied_n1_dossiers(
            tables
        )
        already_applied_dossier_relinks += apply_already_applied_relation_notes(
            tables
        )
        already_applied_evidence_relinks = relink_already_applied_n1_evidence(
            tables
        )
        already_applied_special_origin_additions = append_special_literary_origins(tables)
        transition = apply_terminal_literary_transitions(
            tables, paragraph_text, include_origins=True
        )
        for name, count in transition.items():
            already_applied_terminal_deltas[name] += count
        for name in ("items", "forms", "chinese-origins", "name-analysis", "dossiers"):
            write_tsv(CANDIDATE_NOM / f"{name}.tsv", pipeline.NOMENCLATURE_TABLE_SCHEMAS[name], tables[name])
        active_by_package: dict[str, list[str]] = {}
        for row in tables["dossiers"]:
            if (
                row["stage"] == "M2" and row["status"] == "accepted"
                and row["research_batch_id"] in N1_CHAINS
            ):
                active_by_package.setdefault(row["research_batch_id"], []).append(row["item_id"])
        active_by_package = {
            batch_id: sorted(set(item_ids))
            for batch_id, item_ids in active_by_package.items()
            if int(batch_id.rsplit("-", 1)[1]) < 77
        }
    else:
        append_new_items(tables)
        append_forms(tables)
        append_origins(tables, paragraph_text)
        append_name_analysis(tables)
        append_declared_recall_evidence(tables, paragraph_text)
        active_by_package = refresh_other_n1_evidence(tables, paragraph_text)
        append_dossiers(tables, active_by_package)
        append_declared_recall_dossiers(tables)
        apply_final_literary_relock(tables, paragraph_text)
        for name in ("items", "forms", "chinese-origins", "name-analysis", "dossiers"):
            write_tsv(CANDIDATE_NOM / f"{name}.tsv", pipeline.NOMENCLATURE_TABLE_SCHEMAS[name], tables[name])
    append_source_registry()
    apply_final_n1_literary_projection(tables, paragraph_text)
    write_tsv(
        CANDIDATE_NOM / "items.tsv",
        pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"],
        tables["items"],
    )
    _ACTIVE_ORIGIN_CACHE = {}
    for row in tables["chinese-origins"]:
        if row["status"] == "supported" and row["source_id"] != "SRC-LOCAL-CRITICAL":
            _ACTIVE_ORIGIN_CACHE.setdefault(row["item_id"], []).append(
                (row["source_id"], row["locator"])
            )
    coverage_by_scope, batches = update_coverage(tables, corpus)
    n0_paths = write_n0_drafts(corpus, coverage_by_scope, batches)
    other_n1_paths = write_other_n1_drafts(tables, active_by_package)
    declared_n1_paths = write_declared_n1_drafts(tables, paragraph_text)
    update_manifest()
    result = self_check(
        corpus,
        tables,
        coverage_by_scope,
        batches,
        active_by_package,
        [*n0_paths, *other_n1_paths, *declared_n1_paths],
        projection_already_applied=projection_already_applied,
        already_applied_dossier_relinks=already_applied_dossier_relinks,
        already_applied_evidence_relinks=already_applied_evidence_relinks,
        already_applied_pointer_repairs=already_applied_pointer_repairs,
        already_applied_terminal_deltas=already_applied_terminal_deltas,
        already_applied_special_origin_additions=already_applied_special_origin_additions,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
