#!/usr/bin/env python3
"""Project reviewed M2 literary fragments into the final tracked ledgers.

This is a mechanical compositor.  Every keep/exclude, wording, name analysis,
source judgment, and M1 textual correction comes from a named reviewed input;
the script does not infer literary decisions.
"""

from __future__ import annotations

import copy
import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
STAGING = ROOT / "build" / "staging"
DISCOVERY = ROOT / "data" / "nomenclature" / "discovery"
PRODUCER = "/root/m2_178_200_close_read"


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf") or b"\r" in raw or (raw and not raw.endswith(b"\n")):
        raise ValueError(f"not canonical UTF-8/LF JSONL: {path}")
    rows: list[dict[str, Any]] = []
    for line_number, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line:
            raise ValueError(f"blank JSONL row: {path}:{line_number}")
        value = json.loads(line)
        if not isinstance(value, dict):
            raise ValueError(f"non-object JSONL row: {path}:{line_number}")
        rows.append(value)
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "".join(
        json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
        for row in rows
    )
    path.write_text(text, encoding="utf-8", newline="\n")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def index_unique(rows: list[dict[str, Any]], key: str, label: str) -> dict[Any, dict[str, Any]]:
    result: dict[Any, dict[str, Any]] = {}
    for row in rows:
        value = row.get(key)
        if value in result:
            raise ValueError(f"duplicate {label}: {value}")
        result[value] = row
    return result


def replace_strings(value: Any, replacements: dict[str, str]) -> Any:
    if isinstance(value, str):
        for old, new in replacements.items():
            value = value.replace(old, new)
        return value
    if isinstance(value, list):
        return [replace_strings(item, replacements) for item in value]
    if isinstance(value, dict):
        return {key: replace_strings(item, replacements) for key, item in value.items()}
    return value


def strip_depth_prefix(text: str) -> str:
    return re.sub(r"^[ABCD]层(?:保留|排除)：", "", text).strip()


LITERARY_FILES = [
    "m2-post-n0-literary-fields-helper-0001-0150-v2.jsonl",
    "m2-post-n0-literary-fields-helper-0151-0300-v2.jsonl",
    "m2-post-n0-literary-fields-helper-0301-0450-v3.jsonl",
    "m2-post-n0-literary-fields-helper-0451-0487-v3.jsonl",
    "m2-post-n0-literary-fields-helper-0488-0525-v3.jsonl",
    "m2-post-n0-literary-fields-helper-0526-0600-v3.jsonl",
    "m2-post-n0-literary-fields-helper-0601-0675-v4.jsonl",
    "m2-post-n0-literary-fields-helper-0676-0750-v3.jsonl",
    "m2-post-n0-literary-fields-helper-0751-0900.jsonl",
    "m2-post-n0-literary-fields-helper-0901-1050-v2.jsonl",
    "m2-post-n0-literary-fields-helper-1051-1200-v2.jsonl",
    "m2-post-n0-literary-fields-helper-1201-1351-v2.jsonl",
]

N1_FILES = [
    "m2-post-n0-n1-refinement-helper-0001-0150-v2.jsonl",
    "m2-post-n0-n1-refinement-helper-0151-0300.jsonl",
    "m2-post-n0-n1-refinement-helper-0301-0450.jsonl",
    "m2-post-n0-n1-refinement-helper-0451-0600-v2.jsonl",
    "m2-post-n0-n1-refinement-helper-0601-0750-v4.jsonl",
    "m2-post-n0-n1-refinement-helper-0751-0900.jsonl",
    "m2-post-n0-n1-refinement-helper-0901-1050.jsonl",
    "m2-post-n0-n1-refinement-helper-1051-1200-v2.jsonl",
    "m2-post-n0-n1-refinement-helper-1201-1351-v2.jsonl",
]

METADATA_FILES = [
    "m2-post-n0-metadata-overcollection-audit-0001-0450.jsonl",
    "m2-post-n0-metadata-overcollection-audit-0451-0900.jsonl",
    "m2-post-n0-metadata-overcollection-audit-0901-1351.jsonl",
]

SOURCE_FILES = [
    "m2-post-n0-n1-refinement-helper-0001-0150-source-registration-suggestions-v2.jsonl",
    "m2-post-n0-n1-refinement-helper-0601-0750-source-registration-suggestions.jsonl",
    "m2-post-n0-n1-refinement-helper-1201-1351-source-registration-suggestions-v2.jsonl",
]

DEPTH_ROUTE_FILES = [
    "m2-depth-route-reconciliation-001-082.jsonl",
    "m2-depth-route-reconciliation-083-164.jsonl",
    "m2-depth-route-reconciliation-165-246.jsonl",
]

UPSTREAM_RESEARCH_FILES = [
    "m2-upstream-research-001-082.jsonl",
    "m2-upstream-research-083-164.jsonl",
    "m2-upstream-research-165-246.jsonl",
]

SOURCE_FIELDS = {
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
}

SOURCE_ID_ALIASES = {
    "M2SRC-LOCAL-CRITICAL": "SRC-LOCAL-CRITICAL",
    "M2SRC-CTEXT": "SRC-CTEXT-CLASSICS",
    "M2SRC-CTEXT-LAOZI": "SRC-CTEXT-LAOZI",
    "M2SRC-MOE-DICT": "SRC-MOE-REVISED",
    "M2SRC-CBETA": "SRC-CBETA-CANON",
    "M2SRC-DILA-BUDDHIST": "SRC-DILA-BUDDHIST",
    "M2SRC-DAOINFO": "SRC-DAOINFO-DB",
    "M2SRC-GB-STANDARD": "SRC-GB-STANDARD",
}

SOURCE_CATALOG_PATH = (
    STAGING
    / "m2-repair-20260828-candidate"
    / "nomenclature"
    / "discovery"
    / "m2-chinese-source-catalog-v1.tsv"
)


def registered_source_ids() -> set[str]:
    path = ROOT / "data" / "research" / "sources.tsv"
    with path.open("r", encoding="utf-8", newline="") as handle:
        return {row["source_id"] for row in csv.DictReader(handle, delimiter="\t")}


def catalog_source_definitions() -> dict[str, dict[str, str]]:
    """Normalize legacy discovery IDs to the formal source registry schema."""
    with SOURCE_CATALOG_PATH.open("r", encoding="utf-8", newline="") as handle:
        catalog = {
            row["source_id"]: row
            for row in csv.DictReader(handle, delimiter="\t")
        }
    definitions: dict[str, dict[str, str]] = {}
    for legacy_id, formal_id in SOURCE_ID_ALIASES.items():
        row = catalog.get(legacy_id)
        if row is None:
            raise ValueError(f"legacy source catalog omits {legacy_id}")
        definitions[formal_id] = {
            "source_id": formal_id,
            "tier": row["tier"],
            "language": row["language"],
            "source_kind": row["source_kind"],
            "authority_level": row["authority_level"],
            "title": row["title"],
            "publisher_or_owner": row["publisher_or_owner"],
            "locator": row["url"],
            "accessed_at": row["accessed_at"],
            "allowed_use": row["allowed_use"],
            "notes": row["notes"],
        }
    return definitions


def load_depth_route_reviews() -> dict[str, dict[str, Any]]:
    rows = [row for name in DEPTH_ROUTE_FILES for row in read_jsonl(STAGING / name)]
    by_position = index_unique(rows, "position", "depth-route position")
    by_item = index_unique(rows, "item_id", "depth-route item")
    if set(by_position) != set(range(1, 247)) or len(by_item) != 246:
        raise ValueError("depth-route reconciliation must cover positions 1..246 exactly")
    for row in rows:
        if row.get("disposition") not in {"keep-research", "downgrade-local"}:
            raise ValueError(f"invalid depth-route disposition: {row.get('item_id')}")
        if row.get("recommended_depth") not in {"A", "B", "C", "D"}:
            raise ValueError(f"invalid recommended depth: {row.get('item_id')}")
        if (
            row.get("reviewer_task_id") != "/root/m2_depth_route_001_082"
            or row.get("status") != "counter-reviewed"
            or not row.get("literary_reason")
        ):
            raise ValueError(f"unlocked depth-route review: {row.get('item_id')}")
        if row["disposition"] == "keep-research" and not row.get(
            "required_chinese_research_question"
        ):
            raise ValueError(f"research route lacks a Chinese question: {row['item_id']}")
        if row["disposition"] == "downgrade-local" and row.get(
            "required_chinese_research_question"
        ):
            raise ValueError(f"local downgrade unexpectedly carries a research question: {row['item_id']}")
    return by_item


def load_upstream_research() -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, str]]]:
    rows = [row for name in UPSTREAM_RESEARCH_FILES for row in read_jsonl(STAGING / name)]
    for row in rows:
        row["source_ids"] = [
            SOURCE_ID_ALIASES.get(source_id, source_id)
            for source_id in row.get("source_ids", [])
        ]
        if row.get("primary_source_id"):
            row["primary_source_id"] = SOURCE_ID_ALIASES.get(
                row["primary_source_id"], row["primary_source_id"]
            )
        for source in row.get("sources", []):
            source["source_id"] = SOURCE_ID_ALIASES.get(
                source["source_id"], source["source_id"]
            )
    by_position = index_unique(rows, "position", "upstream-research position")
    by_item = index_unique(rows, "item_id", "upstream-research item")
    routes = load_depth_route_reviews()
    expected = {
        row["position"]: row
        for row in routes.values()
        if row["disposition"] == "keep-research"
    }
    if set(by_position) != set(expected) or len(by_item) != len(expected) != 125:
        raise ValueError("upstream research must cover the 125 keep-research routes exactly")

    source_definitions: dict[str, dict[str, str]] = {}
    allowed_decisions = {
        "supported-upstream",
        "no-upstream-after-search",
        "unresolvable-source",
    }
    for position, row in by_position.items():
        route = expected[position]
        if (
            row.get("item_id") != route["item_id"]
            or row.get("zh_form") != route["zh_form"]
            or row.get("depth") != route["recommended_depth"]
        ):
            raise ValueError(f"upstream research identity drift at position {position}")
        if row.get("decision") not in allowed_decisions or not row.get("claim"):
            raise ValueError(f"invalid upstream research decision: {row.get('item_id')}")
        if not row.get("producer_task_id", "").startswith("/root/"):
            raise ValueError(f"upstream research lacks a canonical task ID: {row['item_id']}")
        if not isinstance(row.get("source_ids"), list) or not isinstance(
            row.get("sources", []), list
        ):
            raise ValueError(f"invalid upstream research source fields: {row['item_id']}")
        for source in row.get("sources", []):
            if not isinstance(source, dict) or SOURCE_FIELDS - set(source):
                raise ValueError(f"incomplete source registration: {row['item_id']}")
            source_id = source["source_id"]
            normalized = {field: source[field] for field in SOURCE_FIELDS}
            prior = source_definitions.get(source_id)
            if prior is not None and prior != normalized:
                raise ValueError(f"conflicting source registration: {source_id}")
            source_definitions[source_id] = normalized

    registered = registered_source_ids()
    catalog_definitions = catalog_source_definitions()
    referenced = {
        source_id
        for row in rows
        for source_id in row["source_ids"]
        if source_id != "SRC-LOCAL-CRITICAL"
    }
    for source_id in sorted(referenced - registered - set(source_definitions)):
        definition = catalog_definitions.get(source_id)
        if definition is None:
            raise ValueError(f"research references an unregistered source: {source_id}")
        source_definitions[source_id] = definition

    known = registered | set(source_definitions)
    for row in rows:
        decision = row["decision"]
        if decision == "supported-upstream":
            primary_source_id = row.get("primary_source_id")
            primary_locator = row.get("primary_locator")
            if (
                not isinstance(primary_source_id, str)
                or not primary_source_id
                or primary_source_id == "SRC-LOCAL-CRITICAL"
                or primary_source_id not in row["source_ids"]
                or primary_source_id not in known
                or not isinstance(primary_locator, str)
                or not primary_locator.strip()
            ):
                raise ValueError(f"supported research lacks a declared primary source: {row['item_id']}")
        elif decision == "no-upstream-after-search":
            if not row.get("research_note"):
                raise ValueError(f"negative search lacks a bounded research note: {row['item_id']}")
        elif bool(row.get("primary_source_id")) != bool(row.get("primary_locator")):
            raise ValueError(f"unresolvable source has a half-filled primary citation: {row['item_id']}")
    return by_item, source_definitions


def load_exact_fragments(names: list[str], label: str) -> dict[int, dict[str, Any]]:
    rows = [row for name in names for row in read_jsonl(STAGING / name)]
    by_line = index_unique(rows, "line_number", label)
    expected = set(range(1, 1352))
    if set(by_line) != expected:
        raise ValueError(
            f"{label} coverage mismatch: missing={sorted(expected-set(by_line))[:10]} "
            f"extra={sorted(set(by_line)-expected)[:10]}"
        )
    return by_line


def paragraph_texts() -> dict[str, str]:
    rows = read_jsonl(ROOT / "build" / "manifests" / "paragraphs.jsonl")
    return {row["paragraph_id"]: row["zh_critical"] for row in rows}


def current_scope_hashes() -> dict[str, str]:
    result = {
        row["source_unit_id"]: row["critical_sha256"]
        for row in read_jsonl(ROOT / "build" / "manifests" / "source-units.jsonl")
    }
    for row in read_jsonl(ROOT / "build" / "manifests" / "volumes.jsonl"):
        result[row["volume_id"]] = hashlib.sha256(
            row["heading_critical"].encode("utf-8")
        ).hexdigest().upper()
    return result


def merge_additions() -> tuple[list[dict[str, Any]], set[str]]:
    base = read_jsonl(
        STAGING / "m2-post-n0-accepted-additions-literary-ledger-final-producer-reviewed.jsonl"
    )
    if len(base) != 1351:
        raise ValueError(f"addition base coverage drift: {len(base)}")
    literary = load_exact_fragments(LITERARY_FILES, "literary fragment")
    n1 = load_exact_fragments(N1_FILES, "N1 fragment")
    metadata = load_exact_fragments(METADATA_FILES, "metadata audit")
    name_patches = index_unique(
        read_jsonl(STAGING / "m2-post-n0-name-analysis-global-audit-patches.jsonl"),
        "item_id",
        "name patch item",
    )
    paragraphs = paragraph_texts()
    recurrence = {
        "single-occurrence": "single",
        "chapter-local": "chapter",
        "volume-local": "volume",
        "single": "single",
        "chapter": "chapter",
        "volume": "volume",
        "cross-volume": "cross-volume",
        "whole-book": "whole-book",
    }
    merged: list[dict[str, Any]] = []
    excluded: set[str] = set()
    for line_number, original in enumerate(base, 1):
        row = copy.deepcopy(original)
        expected_identity = (line_number, row["item_id"], row["zh_form"])
        for fragment, label in (
            (literary[line_number], "literary"),
            (n1[line_number], "N1"),
            (metadata[line_number], "metadata"),
        ):
            actual = (
                fragment.get("line_number"),
                fragment.get("item_id"),
                fragment.get("zh_form", row["zh_form"]),
            )
            if actual != expected_identity:
                raise ValueError(
                    f"{label} identity mismatch at {line_number}: {actual} != {expected_identity}"
                )

        meta = metadata[line_number]
        row.update(
            depth=meta["depth"],
            cultural_density=meta["cultural_density"],
            recurrence_scope=recurrence[meta["recurrence_scope"]],
            mistranslation_risk=meta["mistranslation_risk"],
        )
        if meta["disposition"] == "exclude":
            excluded.add(row["item_id"])
            row["formalization_disposition"] = "exclude"
            row["formalization_reason"] = strip_depth_prefix(meta["literary_rationale"])
        elif meta["disposition"] == "keep":
            row["novel_sense"] = strip_depth_prefix(meta["literary_rationale"])
            row.pop("formalization_disposition", None)
            row.pop("formalization_reason", None)
        else:
            raise ValueError(f"unknown metadata disposition: {meta['disposition']}")

        lit = literary[line_number]
        for field in ("boundary", "counterexamples", "uncertainty_confidence"):
            row[field] = lit[field]
        if isinstance(lit.get("name_analysis"), dict):
            row["name_analysis"] = lit["name_analysis"]

        refinement = n1[line_number]
        for field in ("morphology", "morphology_rationale", "upstream_decision"):
            row[field] = refinement[field]

        patch = name_patches.get(row["item_id"])
        if patch is not None:
            row["name_analysis"] = patch["name_analysis"]
            row["name_analysis_helper_task_id"] = patch["producer_task_id"]
            row["name_analysis_audit_reason"] = patch["reason"]

        row["producer_task_id"] = PRODUCER
        row["status"] = "producer-reviewed"
        merged.append(row)

    if len(excluded) != 16:
        raise ValueError(f"expected 16 literary exclusions, got {len(excluded)}")

    by_id = index_unique(merged, "item_id", "merged addition")
    targeted_replacements = {
        "NOM-002177": {"阵风啸": "陈风啸"},
        "NOM-002622": {"慕云": "暮云"},
        "NOM-002952": {"九子真言": "九字真言"},
        "NOM-002828": {"田茂国": "天茂国"},
        "NOM-002461": {"虚幻子": "幻虚子"},
        "NOM-003140": {"葵地": "癸地"},
        "NOM-003141": {"葵地": "癸地"},
        "NOM-003142": {"葵地": "癸地"},
        "NOM-003311": {"紫目莽": "紫目蟒"},
        "NOM-003280": {"寻峦宗": "寻栾宗"},
        "NOM-002388": {"替天道行驶雷": "替天道行使雷"},
        "NOM-002924": {"朱雀之幕": "朱雀之墓"},
        "NOM-002925": {"朱雀之幕": "朱雀之墓"},
    }
    for index, row in enumerate(merged):
        replacements = targeted_replacements.get(row["item_id"])
        if replacements:
            merged[index] = replace_strings(row, replacements)
    by_id = index_unique(merged, "item_id", "M1-adjusted addition")

    def set_fields(item_id: str, **fields: Any) -> None:
        by_id[item_id].update(fields)

    def set_name_fields(item_id: str, **fields: str) -> None:
        analysis = by_id[item_id].get("name_analysis")
        if not isinstance(analysis, dict):
            raise ValueError(f"missing name analysis for corrected item: {item_id}")
        analysis.update(fields)

    set_fields(
        "NOM-002177",
        context_anchor="SU-000399-P0002",
        anchor_excerpt=paragraphs["SU-000399-P0002"].strip(),
        novel_sense="天道宗白发老者自报陈风啸，王卓随即直呼其名并追叙当年亲自带他入宗；自报、师承回忆与后续复指锁定同一人物。",
        boundary="只收天道宗这名白发老者；风啸声、陈姓他人及无师承承接的同名者排除。旧误形已由连续人物链校正，不保留为受控异名。",
        morphology="[陈（姓）]＋[风啸（双字名）]",
        morphology_rationale="白发老者以‘晚辈天道宗陈风啸’自报，王卓随后直呼其名并追叙亲自带他入宗；自报句法与师徒旧事共同确认陈／风啸的边界。",
        search_scope="联查中文校勘本中陈风啸的自报、王卓呼名与入宗回忆；核心证据锚为SU-000399-P0002、SU-000399-P0011至P0012。",
        upstream_decision={
            "decision": "local-authorial-recombination",
            "source_ids": [],
            "claim": "陈风啸的姓名所指和陈／风啸边界由本书自报、呼名及师承回忆建立；不据名字字面主张外部来源。",
            "locator": "",
        },
        counterexamples="风声呼啸不是姓名；同场自报、王卓呼名及师徒旧事必须同时满足，才归入陈风啸人物链。",
        uncertainty_confidence="高：人物自报与王卓直接呼名相互复证，姓陈、名风啸的边界由完整称名和称呼位置锁定。",
        candidate_keys=["陈风啸|SU-000399-P0002|SU-000399"],
    )
    set_name_fields(
        "NOM-002177",
        notes="自报与王卓呼名共同支持陈姓、风啸为双字名；旧误形只留在校勘记录中。",
        disclosure_constraint="初见已经披露天道宗归属与王卓带其入宗的旧事；当前职阶、境界及其后经历不得由姓名字义补写。",
    )
    set_fields(
        "NOM-002622",
        context_anchor="SU-000567-P0020",
        anchor_excerpt=paragraphs["SU-000567-P0020"].strip(),
        novel_sense="金甲男子点名暮云出列，观众随即反复呼名并说明其九死九生修为；他挑战石萧、败退换人的动作链锁定同一妖将。",
        boundary="只收妖将暮云；暮色云气等普通搭配及无妖将、九死九生链的同名者排除。旧误形已由点名与连续复称校正。",
        morphology="[暮云（整体人物称名）]",
        morphology_rationale="出列号令直接点名暮云，观众与叙述随后十余次以同一称名回指其九死九生修为、挑战石萧及败退经过；内证不足以把两字硬拆为姓与名。",
        search_scope="联查中文校勘本中暮云的出列号令、观众呼名、九死九生修为与挑战石萧的连续人物链；核心锚为SU-000567-P0020、P0023、P0033、P0045。",
        upstream_decision={
            "decision": "local-authorial-recombination",
            "source_ids": [],
            "claim": "暮云作为妖将称名由本书出列、观战与交手链锁定；黄昏云气的字面联想不构成外部姓名来源。",
            "locator": "",
        },
        counterexamples="普通暮云景象不具人物动作与妖将身份；本项也不把九死九生诀或生死妖气吸收入姓名。",
        uncertainty_confidence="高：出列号令、观众呼名、功诀与战斗动作连续，人物所指和正形均已闭合。",
        candidate_keys=["暮云|SU-000567-P0020|SU-000567"],
    )
    set_name_fields(
        "NOM-002622",
        notes="暮云按整体人物称名记录，不强拆姓氏；首锚即为主持者点名出列。",
        disclosure_constraint="首见只披露其妖将身份，九死九生修为与交手表现须按后续段落逐步记录。",
    )
    set_fields(
        "NOM-002952",
        boundary="只收射神车魂兽的九字控制体系，不收佛道一般真言、其他九字口诀或尚未公开的具体九字。",
        morphology_rationale="‘真言’是控制射神车魂兽的口令体系中心，‘九字’由九道封印逐层授予的固定数量落实；王林只吐出已知一字便迫使魂兽转向。",
        counterexamples="普通真言与其他九字口诀排除；正文只公开王林已掌握的一字，不能补造其余八字。",
        uncertainty_confidence="高：仙人玉简、九道封印、逐字掌握与迫使魂兽服从的效果共同锁定‘九字’。",
    )
    set_fields(
        "NOM-002828",
        boundary="只指火焚国邻国、拥有通天塔的三级修真国；其他含‘天茂’字样的地点或普通国名不并入。",
        morphology_rationale="‘国’由边界、邻国关系和中心通天塔落实，‘天茂’是本地国名词干；P0001至P0003的行程、目标与国力说明连续指向同一国家。",
        upstream_decision={
            "decision": "local-authorial-recombination",
            "source_ids": [],
            "claim": "天茂国的地点所指由火焚国邻境、国界行程和通天塔目标共同建立；不据名称字面主张现实地理来源。",
            "locator": "",
        },
        counterexamples="通天塔是天茂国境内目标，不与国名合并；旧误形已由同段连续地理关系校正，不保留为受控表层。",
        uncertainty_confidence="高：邻国关系、通天塔方位与同段连续复称共同锁定天茂国。",
        candidate_keys=["天茂国|SU-000145-P0001|SU-000145"],
    )
    set_fields(
        "NOM-002461",
        boundary="只指与许木斗法、后被清水擒走的红袍净涅修士；‘幻’与‘虚’的普通哲理搭配及其他道号排除。",
        morphology_rationale="神魔子当面以幻虚子指认斗法者，下一章又以同一三字称名连续回指红袍净涅修士；同场神魔子、凌云子等构式支持把末字‘子’读作修士号尾。",
        counterexamples="同场斗法、净涅身份、紫发同伴与被擒事件必须连续吻合；旧倒序误形已校正，不另立人物或受控异名。",
        uncertainty_confidence="高：神魔子第三人称点名、跨章复称与同一被擒结局形成排他人物链。",
        candidate_keys=["幻虚子|SU-000938-P0046|SU-000938"],
    )
    set_name_fields(
        "NOM-002461",
        notes="幻虚子按完整道号式称名记录；‘幻’‘虚’不拆作玄理短语，也不据号尾推定姓氏。",
        disclosure_constraint="首见由神魔子指认斗法者，下一章的净涅身份、同伴关系与被擒结局只能随叙事次序补入。",
    )
    set_fields(
        "NOM-003311",
        boundary="只收归元宗五阶镇宗兽紫目蟒及其持续守宗的同一个体；一般紫黑巨蟒、蛇形法宝和其他蟒类排除。",
        morphology_rationale="老掌门直接点明五阶紫目蟒并指定它为镇宗之兽，后续黑色巨蟒的守宗行动与畏惧反应持续回指同一个体；‘蟒’由物种中心及多处复称确认。",
        counterexamples="兽种须同时满足紫目、五阶、归元宗镇宗与守护行动链；旧误形已由紧邻兽类中心词和复指校正。",
        uncertainty_confidence="高：巨蟒外形、镇宗身份、连续动作与多处正形共同锁定‘蟒’。",
    )
    set_fields(
        "NOM-003142",
        zh_form="癸地",
        morphology="[癸（壬癸水的次位天干）]＋[地（天地灵三式中的地式喝名）]",
        morphology_rationale="同段先列甲乙、庚辛、丙丁、壬癸，灵式取丙、甲、庚、壬，地式依次取丁、乙、辛、癸；‘癸’与玄武壬癸水的次位严格闭合。",
        novel_sense="玄武一方在四圣器第二重融一时喝出癸地，与丁地、乙地、辛地并行；融合后的长剑仍显玄武虚影，确认它是玄武圣器地式分式。",
        boundary="只收玄武圣器地式印决；普通癸位、方位干支和其他含地术名排除，也不与壬灵合并。",
        counterexamples="一般天干枚举不构成术名；本项必须处在四圣器天地灵三式的并行发动链中。",
        uncertainty_confidence="高：壬癸水明列、两轮首末位对举与四器融一共同排他锁定癸地。",
        anchor_excerpt=paragraphs["SU-001069-P0052"].strip(),
        candidate_keys=["癸地|SU-001069-P0052|SU-001069"],
    )
    for item_id in ("NOM-003140", "NOM-003141"):
        by_id[item_id]["anchor_excerpt"] = paragraphs["SU-001069-P0052"].strip()
        by_id[item_id]["boundary"] = by_id[item_id]["boundary"].replace("葵地", "癸地")
        by_id[item_id]["counterexamples"] = by_id[item_id]["counterexamples"].replace("葵地", "癸地")

    set_fields(
        "NOM-002925",
        zh_form="朱雀墓",
        first_source_unit="SU-000424",
        context_anchor="SU-000424-P0037",
        recurrence_scope="cross-volume",
        mistranslation_risk="critical",
        novel_sense="朱雀墓以朱雀山为入口，受修星之晶力量笼罩，是历代朱雀传承、安葬与各方抽取命魂的封闭葬域；内部中心另有一代朱雀之墓。",
        boundary="只收这一整体葬域；‘朱雀之墓’在SU-000420-P0020是指向同一葬域的带助词表层，一代朱雀之墓则是内部更具体的历代墓位，不另把普通朱雀意象或一般坟墓并入。",
        morphology="[朱雀（传承与葬域限定）]＋[墓（地点中心）]",
        morphology_rationale="‘墓’由进入、开启、内外分区与安葬功能共同确认为地点中心；‘朱雀’限定历代朱雀传承。带助词的‘朱雀之墓’不改变同一葬域所指。",
        search_scope="中文critical全书联查‘朱雀墓’、‘朱雀之墓’及‘一代朱雀之墓’，以SU-000424-P0037、SU-000427-P0043至P0052和SU-000420-P0020区分整体葬域、受控表层与内部墓位。",
        upstream_decision={
            "decision": "local-authorial-recombination",
            "source_ids": [],
            "claim": "中文critical以内外分区、修星之晶、历代朱雀安葬与命魂抽取共同建立朱雀墓的小说地点义；不据普通墓葬词汇主张外部完整专名来源。",
            "locator": "",
        },
        anchor_excerpt=paragraphs["SU-000424-P0037"].strip(),
        counterexamples="朱雀山是入口所在山体，修星之晶是笼罩葬域的核心，二者均不等于朱雀墓；一代朱雀之墓是内部更具体墓位。",
        uncertainty_confidence="高：开启、进入、人数限制、内外分区和跨章回指共同锁定整体地点；内部历代墓位的精细拓扑仍只按正文明示区分。",
        candidate_keys=[
            "朱雀墓|SU-000424-P0037|SU-000424",
        ],
    )
    set_fields(
        "NOM-002924",
        novel_sense="现任朱雀子直呼乾平海，并说明他是上一代朱雀子、曾属意云雀子继承，死后肉身未入朱雀之墓而被卖给尸阴宗；乾风又是其后人。",
    )
    set_fields(
        "NOM-002388",
        anchor_excerpt=paragraphs["SU-000703-P0040"].strip(),
        novel_sense="正文先说太古雷龙替天道行使雷之权利，王林随后实际调动万雷，并以同一表层解释雷龙咆哮；它是可继承、可施用的雷霆权限。",
        uncertainty_confidence="高：同一设定跨章反复以‘行使’说明受天道授予的雷霆权限；‘权利／权力’两种名词表层仍按原文边界保留。",
    )
    set_fields(
        "NOM-003280",
        anchor_excerpt=paragraphs["SU-001226-P0024"].strip(),
        morphology="[赵（姓）]＋[龙（单字名）]",
        morphology_rationale="赵龙以寻栾宗外事长老身份被连续称呼，后续交锋仍由同一人物承担；赵姓位置与单字名边界稳定。",
    )

    # Project the independently written depth audit and Chinese-source research.
    # This block validates identities and copies judgments; it does not infer a
    # depth or source disposition from surface features.
    routes = load_depth_route_reviews()
    research, _ = load_upstream_research()
    if set(routes) - set(by_id):
        raise ValueError(f"depth-route item is absent from additions: {sorted(set(routes)-set(by_id))[:10]}")
    for item_id, route in routes.items():
        row = by_id[item_id]
        if (
            row["zh_form"] != route["zh_form"]
            or row["depth"] != route["current_depth"]
            or item_id in excluded
        ):
            raise ValueError(f"depth-route owner drift: {item_id}")
        row["depth"] = route["recommended_depth"]
        row["depth_route_review"] = {
            "position": route["position"],
            "current_depth": route["current_depth"],
            "final_depth": route["recommended_depth"],
            "disposition": route["disposition"],
            "literary_reason": route["literary_reason"],
            "required_chinese_research_question": route[
                "required_chinese_research_question"
            ],
            "reviewer_task_id": route["reviewer_task_id"],
            "status": route["status"],
        }
        if route["disposition"] == "downgrade-local":
            upstream = row["upstream_decision"]
            if (
                upstream.get("decision") != "local-authorial-recombination"
                or upstream.get("source_ids")
                or upstream.get("locator")
            ):
                raise ValueError(f"local downgrade has a nonlocal upstream claim: {item_id}")
            continue

        finding = research.get(item_id)
        if finding is None:
            raise ValueError(f"keep-research route lacks a research result: {item_id}")
        decision = finding["decision"]
        claim = finding["claim"].strip()
        if decision == "supported-upstream":
            formal_upstream = {
                "decision": decision,
                "source_ids": [finding["primary_source_id"]],
                "claim": claim,
                "locator": finding["primary_locator"].strip(),
            }
        elif decision == "no-upstream-after-search":
            formal_upstream = {
                "decision": decision,
                "source_ids": [],
                "claim": claim,
                "locator": "",
                "search_record": {
                    "question": route["required_chinese_research_question"],
                    "research_note": finding["research_note"],
                    "researcher_task_id": finding["producer_task_id"],
                },
            }
        else:
            primary_source_id = finding.get("primary_source_id", "")
            primary_locator = finding.get("primary_locator", "")
            formal_upstream = {
                "decision": decision,
                "source_ids": [primary_source_id] if primary_source_id else [],
                "claim": claim,
                "locator": primary_locator,
            }
        row["upstream_decision"] = formal_upstream
        question = route["required_chinese_research_question"].strip()
        note = finding.get("research_note", "").strip()
        if note:
            row["search_scope"] = f"{question} 检索记录：{note}"
        row["upstream_research_audit"] = {
            "position": finding["position"],
            "researcher_task_id": finding["producer_task_id"],
            "decision": decision,
            "searched_source_ids": finding["source_ids"],
            "searched_locators": finding.get("locator", []),
            "research_note": finding.get("research_note", ""),
        }

    return merged, excluded


def merge_dispositions(
    additions: list[dict[str, Any]], excluded: set[str]
) -> list[dict[str, Any]]:
    rows = read_jsonl(
        STAGING / "m2-post-n0-candidate-dispositions-literary-ledger-lean-final-producer-reviewed.jsonl"
    )
    by_item = index_unique(additions, "item_id", "addition for dispositions")
    by_authority: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        key = row.get("authoritative_candidate_key")
        if isinstance(key, str) and key:
            by_authority.setdefault(key, []).append(row)
    for key, grouped in by_authority.items():
        if len(grouped) == 1:
            continue
        roles = {row.get("formal_projection_role") for row in grouped}
        surfaces = {row.get("surface") for row in grouped}
        if roles != {"history-trace", "authority"} or len(grouped) != 2 or len(surfaces) != 1:
            raise ValueError(f"unexplained duplicate authoritative candidate key: {key}")
    excluded_allocations: set[str] = set()
    for item_id in excluded:
        item = by_item[item_id]
        matches = list({
            id(row): row
            for key in item["candidate_keys"]
            for row in by_authority.get(key, [])
        }.values())
        if not matches:
            raise ValueError(f"excluded addition has no candidate authority row: {item_id}")
        for row in matches:
            row["disposition"] = "reject-literary-overcollection"
            row["formal_projection_role"] = "excluded-by-literary-metadata-audit"
            row["requires_batch_reopen"] = False
            row["final_rejection_reason"] = item["formalization_reason"]
            row["excluded_item_allocation"] = item_id
        excluded_allocations.add(item_id)
    if excluded_allocations != excluded:
        raise ValueError("excluded candidate disposition coverage is incomplete")

    targeted = {
        ("陈风啸", "SU-000399-P0012"): {"阵风啸": "陈风啸"},
        ("暮云", "SU-000567-P0023"): {"慕云": "暮云"},
        ("九字真言", "SU-000514-P0053"): {"九子真言": "九字真言"},
        ("天茂国", "SU-000145-P0001"): {"田茂国": "天茂国"},
        ("幻虚子", "SU-000938-P0046"): {"虚幻子": "幻虚子"},
        ("紫目蟒", "SU-001124-P0024"): {"紫目莽": "紫目蟒"},
        ("赵龙", "SU-001226-P0024"): {"寻峦宗": "寻栾宗"},
        ("雷之权利", "SU-000703-P0040"): {"替天道行驶雷": "替天道行使雷"},
    }
    for index, row in enumerate(rows):
        replacement = targeted.get((row.get("surface"), row.get("first_anchor")))
        if replacement:
            rows[index] = replace_strings(row, replacement)

    chen_fengxiao = next(
        row for row in rows
        if row.get("surface") == "陈风啸" and row.get("first_anchor") == "SU-000399-P0012"
    )
    chen_fengxiao.update(
        first_anchor="SU-000399-P0002",
        final_first_anchor="SU-000399-P0002",
        authoritative_first_anchor="SU-000399-P0002",
        evidence="天道宗白发老者在P0002自报陈风啸，王卓随后直呼其名并追叙亲自带他入宗；自报、呼名和师承旧事锁定同一人物。",
        exclusion_test="只收天道宗这名白发老者；风啸声、陈姓他人及无师承承接的同名者排除。",
        authoritative_candidate_key="陈风啸|SU-000399-P0002|SU-000399",
        formal_projection_role="authority",
    )
    mu_yun = next(
        row for row in rows
        if row.get("surface") == "暮云" and row.get("first_anchor") == "SU-000567-P0023"
    )
    mu_yun.update(
        first_anchor="SU-000567-P0020",
        final_first_anchor="SU-000567-P0020",
        authoritative_first_anchor="SU-000567-P0020",
        evidence="金甲男子在P0020点名暮云出列，观众与叙述随后反复呼名并写其九死九生修为、挑战石萧及败退经过，人物链无分岔。",
        exclusion_test="只收妖将暮云；暮色云气、无妖将身份的同名者及九死九生诀本身排除。",
        authoritative_candidate_key="暮云|SU-000567-P0020|SU-000567",
        formal_projection_role="authority",
    )

    clean_candidate_wording = {
        ("幻虚子", "SU-000938-P0046"): {
            "evidence": "神魔子当面以幻虚子指认与许木斗法者，下一章又连续以同一称名回指红袍净涅修士，直至清水将其擒走。",
            "exclusion_test": "只收这一红袍净涅修士；幻与虚的普通哲理搭配、其他道号及无同场斗法和被擒链者排除。",
        },
        ("天茂国", "SU-000145-P0001"): {
            "evidence": "青衫老者离开火焚国、越过边界进入邻国天茂国，目标始终是该国中心通天塔；P0001至P0003的行程和国力说明连续。",
            "exclusion_test": "只收火焚国邻国、拥有通天塔的三级修真国；通天塔本体、其他含天茂字样的地点与普通国名排除。",
        },
        ("九字真言", "SU-000514-P0053"): {
            "evidence": "仙人玉简以九道封印逐字传下九字真言；王林吐出已知一字后，抗命魂兽即被迫转向攻击敌人。",
            "exclusion_test": "只收射神车魂兽的九字控制体系；佛道一般真言、其他九字口诀及正文未公开的其余字排除。",
        },
        ("紫目蟒", "SU-001124-P0024"): {
            "evidence": "归元宗老掌门直接点明五阶紫目蟒并指定其为镇宗之兽，后文守宗行动与畏惧反应持续回指同一个体。",
            "exclusion_test": "只收归元宗五阶镇宗兽及其连续行动链；一般紫黑巨蟒、蛇形法宝与其他蟒类排除。",
        },
    }
    for row in rows:
        correction = clean_candidate_wording.get((row.get("surface"), row.get("first_anchor")))
        if correction:
            row.update(correction)

    guidi = next(
        row for row in rows
        if row.get("surface") == "葵地" and row.get("first_anchor") == "SU-001069-P0052"
    )
    guidi.update(
        surface="癸地",
        evidence=(
            "同段先列甲乙、庚辛、丙丁、壬癸；灵式取丙、甲、庚、壬，"
            "地式取丁、乙、辛、癸。玄武一方在四器融一时喝出癸地并保留玄武虚影。"
        ),
        exclusion_test="只收玄武圣器地式分式；普通天干位置、其他含地术名与壬灵排除。",
        authoritative_candidate_key="癸地|SU-001069-P0052|SU-001069",
        target_candidate_key="",
    )
    for index, row in enumerate(rows):
        rows[index] = replace_strings(row, {"葵地": "癸地"})
    zhuque = next(
        row for row in rows
        if row.get("surface") == "朱雀之幕" and row.get("first_anchor") == "SU-000420-P0020"
    )
    zhuque.update(
        surface="朱雀墓",
        first_anchor="SU-000424-P0037",
        evidence_anchors=[
            "SU-000420-P0020",
            "SU-000424-P0037",
            "SU-000427-P0043",
            "SU-000427-P0050",
        ],
        evidence="朱雀墓由开启、进入、人数限制和内外分区稳定成地名；朱雀之墓在乾平海安葬语境中指向同一整体葬域。",
        exclusion_test="朱雀山只是入口，修星之晶是笼罩核心，一代朱雀之墓是内部具体墓位；三者不与整体朱雀墓混同。",
        source_scope_id="SU-000424",
        final_first_anchor="SU-000424-P0037",
        authoritative_first_anchor="SU-000424-P0037",
        authoritative_source_scope_id="SU-000424",
        authoritative_candidate_key="朱雀墓|SU-000424-P0037|SU-000424",
        formal_projection_role="authority",
    )
    for row in rows:
        if row.get("surface") in {"田茂国", "虚幻子"}:
            row["disposition"] = "reject-corrected-source-form"
            row["formal_projection_role"] = "retired-by-m1-critical-correction"
            row["requires_batch_reopen"] = False
            row["final_rejection_reason"] = "该表层只来自已由书内排他证据校正的旧误形，不再登记为受控异名。"
        row["producer_task_id"] = PRODUCER
        row["status"] = "producer-reviewed"
    if len(rows) != 1667:
        raise ValueError(f"candidate disposition coverage drift: {len(rows)}")
    return rows


def merge_forms(excluded: set[str]) -> list[dict[str, Any]]:
    rows = read_jsonl(
        STAGING / "m2-post-n0-accepted-forms-literary-ledger-lean-final-producer-reviewed.jsonl"
    )
    rows = [
        row for row in rows
        if (row.get("item_id"), row.get("zh_form"))
        not in {
            ("NOM-002828", "田茂国"),
            ("NOM-002461", "虚幻子"),
            ("NOM-000952", "二劫"),
        }
        and row.get("item_id") not in excluded
    ]
    form_updates = {
        ("NOM-000682", "祁连山"): {
            "anchor": "SU-000674-P0009",
            "unit": "SU-000674",
        },
        ("NOM-000969", "蓝月"): {
            "anchor": "SU-001303-P0052",
            "unit": "SU-001303",
        },
        ("NOM-000781", "梦道种魔"): {
            "anchor": "SU-001413#heading",
            "unit": "SU-001413",
        },
    }
    for row in rows:
        update = form_updates.get((row.get("item_id"), row.get("zh_form")))
        if update:
            row.update(update)
    rows.append(
        {
            "item_id": "NOM-002925",
            "zh_form": "朱雀之墓",
            "relation_type": "alias-surface",
            "anchor": "SU-000420-P0020",
            "unit": "SU-000420",
            "boundary": "只在历代朱雀安葬与朱雀墓整体葬域的同指语境中使用；‘一代朱雀之墓’另含具体代次限定，不把一般‘朱雀＋墓’组合自动并入。",
            "candidate_keys": ["correction:NOM-002925"],
            "producer_task_id": PRODUCER,
            "status": "producer-reviewed",
        }
    )
    pairs = [(row["item_id"], row["zh_form"]) for row in rows]
    if len(rows) != 295 or len(pairs) != len(set(pairs)):
        raise ValueError(f"accepted form census/identity drift: {len(rows)}")
    return rows


def merge_corrections() -> list[dict[str, Any]]:
    base = read_jsonl(
        STAGING / "m2-post-n0-existing-item-corrections-literary-ledger-lean-final-producer-reviewed.jsonl"
    )
    by_id = index_unique(base, "item_id", "existing correction")
    correction_1038 = {
        "context_anchor": "SU-001226-P0016",
        "notes": (
            "本书义：寻栾宗是七阶宗派，赵龙任外事长老并与仙音门私交甚密；"
            "义界：只收该宗门，三处旧误形已由人物寻栾之名、宗门自称与连续指称校正，"
            "不再作为异名；精确锚：SU-001226-P0016、P0018、P0024。"
        ),
        "novel_sense": "寻栾宗是七阶宗派，赵龙任其外事长老，并与仙音门私交甚密；三处连续宗名均由书内排他证据定为寻栾宗。",
        "counterexamples": "不把寻栾宗拆成两个近形宗派，也不保留已校正旧误形为自由替换表层；赵龙的职务和仙音门私交只服务于同一组织链。",
        "morphology": "[寻栾（以人物寻栾命名的宗门专名）]＋[宗（宗派中心）]",
        "search_scope": "联查SU-001226-P0016、P0018、P0024及后文寻栾宗复称；旧误形只作为底本校勘历史，不进入受控forms。",
    }
    row = by_id.get("NOM-001038")
    if row is None:
        row = {
            "item_id": "NOM-001038",
            "correction": correction_1038,
            "source_records": ["SU-001226|M1-M2-XSR-20260831-003-XUNLUAN-ZONG"],
            "producer_task_id": PRODUCER,
            "status": "producer-reviewed",
        }
        base.append(row)
        by_id[row["item_id"]] = row
    else:
        row["correction"].update(correction_1038)

    rewrite_paths = [
        STAGING / "m2-existing-name-analysis-rewrites-001-059.jsonl",
        STAGING / "m2-existing-name-analysis-rewrites-060-118.jsonl",
    ]
    rewrites = [entry for path in rewrite_paths for entry in read_jsonl(path)]
    positions = [entry.get("position") for entry in rewrites]
    if positions != list(range(1, 119)):
        raise ValueError("existing-name rewrite positions must be exactly 1..118")
    for entry in rewrites:
        item_id = entry["item_id"]
        row = by_id.get(item_id)
        if row is None:
            row = {
                "item_id": item_id,
                "correction": {},
                "source_records": [f"{entry['zh_form']}|existing-name-analysis-literary-reread"],
                "producer_task_id": PRODUCER,
                "status": "producer-reviewed",
            }
            base.append(row)
            by_id[item_id] = row
        name_correction = dict(entry["name_correction"])
        name_correction.pop("name_analysis_id", None)
        row["name_correction"] = name_correction
        row["name_correction_reason"] = entry["reason"]
        row["name_helper_task_id"] = entry["producer_task_id"]
    for row in base:
        row["producer_task_id"] = PRODUCER
        row["status"] = "producer-reviewed"
    return base


def merge_sources() -> list[dict[str, Any]]:
    rows = [row for name in SOURCE_FILES for row in read_jsonl(STAGING / name)]
    by_id = index_unique(rows, "source_id", "source addition")
    required_existing = {
        "SRC-CCDI-XIAOTI-RENZHI-BEN",
        "SRC-EDUCLOUD-DAYIN-CHAOSHI",
        "SRC-CPC-12371-XINGHUO-LIAOYUAN",
        "SRC-GMW-QINGYUAN-KANSHAN",
    }
    if set(by_id) != required_existing:
        raise ValueError(f"base source addition identity drift: {sorted(by_id)}")

    _, research_sources = load_upstream_research()
    already_registered = registered_source_ids()
    for source_id, source in sorted(research_sources.items()):
        if source_id in already_registered:
            continue
        if source_id in by_id:
            comparable = {field: by_id[source_id][field] for field in SOURCE_FIELDS}
            if comparable != source:
                raise ValueError(f"research source conflicts with a base addition: {source_id}")
            continue
        row = dict(source)
        rows.append(row)
        by_id[source_id] = row
    for row in rows:
        row["producer_task_id"] = PRODUCER
        row["status"] = "producer-reviewed"
    return rows


def merge_n0(
    additions: list[dict[str, Any]], excluded: set[str]
) -> list[dict[str, Any]]:
    rows = read_jsonl(STAGING / "m2-n0-final-producer-literary-ledger-terminal.jsonl")
    by_scope = index_unique(rows, "scope_id", "final N0 scope")
    hashes = current_scope_hashes()
    additions_by_id = index_unique(additions, "item_id", "addition for N0")
    excluded_by_scope: dict[str, list[dict[str, Any]]] = {}
    for item_id in excluded:
        item = additions_by_id[item_id]
        excluded_by_scope.setdefault(item["first_source_unit"], []).append(item)
    for row in rows:
        row["source_critical_sha256"] = hashes[row["scope_id"]]
        row["item_ids"] = [item_id for item_id in row["item_ids"] if item_id not in excluded]
        for item in excluded_by_scope.get(row["scope_id"], []):
            reason = item["formalization_reason"]
            row["exclusions"] += f" “{item['zh_form']}”不另立项：{reason}"
        row["producer_task_id"] = PRODUCER
        row["status"] = "producer-reviewed"

    # NOM-002925 is now the stable overall place name 朱雀墓, first anchored in
    # SU-000424; SU-000420 retains the grammatical form 朱雀之墓 as evidence.
    by_scope["SU-000420"]["item_ids"] = [
        item_id for item_id in by_scope["SU-000420"]["item_ids"]
        if item_id != "NOM-002925"
    ]
    if "NOM-002925" not in by_scope["SU-000424"]["item_ids"]:
        by_scope["SU-000424"]["item_ids"].append("NOM-002925")
        by_scope["SU-000424"]["item_ids"].sort()

    global_replacements = {
        "葵地": "癸地",
        "紫目莽": "紫目蟒",
        "寻峦宗": "寻栾宗",
        "阵风啸": "陈风啸",
        "慕云": "暮云",
        "九子真言": "九字真言",
        "田茂国": "天茂国",
        "虚幻子": "幻虚子",
        "朱雀之幕": "朱雀之墓",
    }
    for index, row in enumerate(rows):
        rows[index] = replace_strings(row, global_replacements)
    by_scope = index_unique(rows, "scope_id", "M1-adjusted N0 scope")

    by_scope["SU-000145"].update(
        findings=by_scope["SU-000145"]["findings"].replace(
            "SU-000145-P0001-P0003写青衫老者前往天茂国通天塔查问上级使者，P0002同时出现天茂国异写；",
            "SU-000145-P0001至P0003连续写青衫老者前往天茂国通天塔查问上级使者；",
        ),
        candidate_boundaries=by_scope["SU-000145"]["candidate_boundaries"].replace(
            "天茂国在SU-000145-P0001首现，P0002同句先写天茂国、后又写天茂国，二者暂作同地异写候选；",
            "天茂国在SU-000145-P0001首现，P0002与P0003连续复称同一邻国及其通天塔；",
        ),
        rationale=by_scope["SU-000145"]["rationale"].replace("国名异写", "国名定形"),
    )
    by_scope["SU-000399"].update(
        findings=by_scope["SU-000399"]["findings"].replace(
            "SU-000399-P0002与P0012对天道宗老者出现‘陈风啸／陈风啸’两种相邻写法；",
            "SU-000399-P0002自报陈风啸，P0011与P0012由王卓呼名并回叙师徒旧事；",
        ),
        exclusions=by_scope["SU-000399"]["exclusions"].replace(
            "陈风啸两写需保留正文异写证据，不擅自统一；",
            "陈风啸由自报、呼名与师徒回忆锁定，旧误形只存校勘历史；",
        ),
    )
    by_scope["SU-000420"]["candidate_boundaries"] = by_scope["SU-000420"]["candidate_boundaries"].replace(
        "朱雀之墓是历代朱雀肉身原应安葬之处；",
        "朱雀之墓指向后文稳定称作朱雀墓的整体葬域；",
    )
    by_scope["SU-000514"]["exclusions"] = by_scope["SU-000514"]["exclusions"].replace(
        "九字真言不吸收原文紧接出现的九字真言异写，也不能补出尚未公开的九个字。",
        "九字真言由九道封印与逐字掌握机制锁定，但不能补出尚未公开的九个字。",
    )
    by_scope["SU-000567"]["candidate_boundaries"] = by_scope["SU-000567"]["candidate_boundaries"].replace(
        "暮云在P0023起连续复现，P0020的暮云是同一妖将的单字异写；",
        "暮云在P0020出列号令中即获点名，P0023起由观众连续复称；",
    )
    by_scope["SU-000939"].update(
        findings=by_scope["SU-000939"]["findings"].replace(
            "P0008-P0050连续以幻虚子回指红袍男子，但P0040、P0053倒作幻虚子。",
            "P0008-P0053连续以幻虚子回指同一红袍净涅修士。",
        ),
        candidate_boundaries=by_scope["SU-000939"]["candidate_boundaries"].replace(
            "幻虚子与幻虚子处在同一人物、同一战局和清水擒获双人组中，是字序倒换的姓名表层关系。",
            "幻虚子由同一战局、净涅身份、紫发同伴与清水擒获结局闭合为单一人物。",
        ),
        rationale=by_scope["SU-000939"]["rationale"].replace("两种倒序人物表层、", "幻虚子这一稳定人物称名、"),
    )
    by_scope["SU-001069"].update(
        exclusions=(
            "青木、七块残金、水浪与四圣兽外形都是圣器形态，不另立无名器物。"
            "青龙圣器和白虎圣器在本章未逐字出现，不能由平行结构补造。"
            "癸地由壬癸水及丁、乙、辛、癸的次位序列排他锁定。"
        ),
        rationale=(
            "本篇同时给出四圣器的实体成员、天地灵三式的上位名称与灵、地两组并行分式；"
            "癸地的校勘又让四组天干次位严格闭合，形态材料和未出现的对称名称仍不能代替逐字证据。"
        ),
    )
    by_scope["SU-001126"]["exclusions"] = by_scope["SU-001126"]["exclusions"].replace(
        "P0012的紫目蟒是紫目蟒在同一镇宗兽链中的同一正形。",
        "P0012的紫目蟒与前后镇宗兽链完全同指，旧误形已按兽类中心与紧邻复称校正。",
    )
    by_scope["SU-001129"]["exclusions"] = by_scope["SU-001129"]["exclusions"].replace(
        "紫目蟒与P0042的紫目蟒是同一镇宗兽的同一正形，不另分物种。",
        "P0040至P0042的紫目蟒是同一镇宗兽的连续动作链，不另分物种。",
    )
    by_scope["SU-001226"].update(
        candidate_boundaries=by_scope["SU-001226"]["candidate_boundaries"].replace(
            "NOM-001038主形寻栾宗与较早出现的寻栾宗是同一组织受限异形。",
            "NOM-001038寻栾宗由人物寻栾之名、宗门自称与连续组织指称锁定。",
        ),
        exclusions=by_scope["SU-001226"]["exclusions"] + " 旧误形不再登记为受控宗名表层。",
    )
    by_scope["SU-000703"]["findings"] += " P0040对太古雷龙代天掌雷的叙述已依后文同设定锁定谓词‘行使’。"

    return rows


def join_sentences(*parts: str) -> str:
    cleaned: list[str] = []
    for part in parts:
        text = part.strip()
        if not text:
            continue
        if text[-1] not in "。！？；":
            text += "。"
        cleaned.append(text)
    return "".join(cleaned)


def name_morphology(zh_form: str, analysis: dict[str, Any]) -> str:
    structure = analysis["structure_type"]
    surname = analysis.get("surname_zh", "")
    given = analysis.get("given_name_zh", "")
    if structure == "han-surname-given":
        return f"[{surname}（姓）]＋[{given}（名）]"
    if structure == "compound-surname-given":
        return f"[{surname}（复姓）]＋[{given}（名）]"
    if structure == "nickname":
        suffix = f"；后文明确姓{surname}" if surname else ""
        return f"[{zh_form}（亲称或昵称整体{suffix}）]"
    if structure == "title":
        suffix = f"；持有者后文明确姓{surname}" if surname else ""
        return f"[{zh_form}（人物称号整体{suffix}）]"
    if structure == "daoist-name":
        return f"[{zh_form}（道号式整体称名）]"
    if structure == "non-han-or-uncertain":
        return f"[{zh_form}（整体称名；姓—名边界未定）]"
    raise ValueError(f"unsupported name structure: {structure} for {zh_form}")


def name_uncertainty(analysis: dict[str, Any]) -> str:
    structure = analysis["structure_type"]
    if structure == "non-han-or-uncertain":
        return "人物称名与所指可由中文内证确认；正文不足以确认汉式姓—名边界，故保持整体并保留结构不确定性。"
    if structure == "title":
        return "称号功能与持有范围由所列呼语、职衔或制度关系支持；本名、称号来历及后续身份只按正文明示记录。"
    if structure == "daoist-name":
        return "整体道号式用法由复称、职能或号尾语境支持；不据此推定姓氏、本名或号源。"
    if structure == "nickname":
        return "亲称或昵称用法由称呼关系和场景支持；正式姓名只按后文明确披露记录，不反向改写首见。"
    if structure == "compound-surname-given":
        return "复姓—名边界由中文呼名、自报、亲属或连续人物链确认；名字字义只作语感说明，不推演命运。"
    return "姓—名边界由中文呼名、自报、亲属或连续人物链确认；名字字义只作语感说明，不推演身世与命运。"


def merge_n1(
    additions: list[dict[str, Any]],
    excluded: set[str],
    corrections: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    old = read_jsonl(STAGING / "m2-n1-final-producer-literary-ledger-terminal.jsonl")
    records = {
        row["item_id"]: row for row in old if row["item_id"] not in excluded
    }
    for item in additions:
        if item["item_id"] in excluded:
            continue
        records[item["item_id"]] = {
            "item_id": item["item_id"],
            "batch_id": item["n1_batch"],
            "zh_form": item["zh_form"],
            "kind": item["kind"],
            "context_anchor": item["context_anchor"],
            "anchor_excerpt": item["anchor_excerpt"],
            "morphology": item["morphology"],
            "morphology_rationale": item["morphology_rationale"],
            "novel_sense": item["novel_sense"],
            "counterexamples": item["counterexamples"],
            "uncertainty_confidence": item["uncertainty_confidence"],
            "producer_task_id": PRODUCER,
            "status": "producer-reviewed",
        }
    paragraphs = paragraph_texts()
    records["NOM-001038"] = {
        "item_id": "NOM-001038",
        "batch_id": "M2-N1-0052",
        "zh_form": "寻栾宗",
        "kind": "organization",
        "context_anchor": "SU-001226-P0016",
        "anchor_excerpt": paragraphs["SU-001226-P0016"].strip(),
        "morphology": "[寻栾（以人物寻栾命名的宗门专名）]＋[宗（宗派中心）]",
        "morphology_rationale": "人物寻栾与宗门自称在同一回忆中相接，后文又以赵龙外事长老身份复证；‘宗’由宗派层级和长老职衔锁定。",
        "novel_sense": "寻栾宗是七阶宗派，赵龙任其外事长老并与仙音门私交甚密；宗名由人物寻栾之名、宗门自称和连续复指共同确定。",
        "counterexamples": "不把旧误形保留成第二宗门或自由替换表层；其他以人物命名的宗派也不能只因后缀‘宗’并入。",
        "uncertainty_confidence": "高：人物名、宗门自称、七阶层级与外事长老关系形成排他证据链。",
        "producer_task_id": PRODUCER,
        "status": "producer-reviewed",
    }

    cleanup_path = STAGING / "m2-n1-workflow-contamination-rewrites-20260831.jsonl"
    if cleanup_path.exists():
        rewrites = read_jsonl(cleanup_path)
        rewrite_by_id = index_unique(rewrites, "item_id", "N1 workflow cleanup")
        if len(rewrite_by_id) != 155:
            raise ValueError(f"N1 workflow cleanup census drift: {len(rewrite_by_id)}")
        allowed = {
            "morphology",
            "morphology_rationale",
            "novel_sense",
            "counterexamples",
            "uncertainty_confidence",
        }
        for item_id, rewrite in rewrite_by_id.items():
            record = records.get(item_id)
            replacement = rewrite.get("replacement")
            if record is None or rewrite.get("zh_form") != record.get("zh_form"):
                raise ValueError(f"N1 workflow cleanup identity mismatch: {item_id}")
            if (
                not isinstance(replacement, dict)
                or not replacement
                or set(replacement) - allowed
                or any(not isinstance(value, str) or not value.strip() for value in replacement.values())
            ):
                raise ValueError(f"invalid N1 workflow cleanup replacement: {item_id}")
            record.update(replacement)

    for correction in corrections:
        analysis = correction.get("name_correction")
        if not isinstance(analysis, dict):
            continue
        item_id = correction["item_id"]
        record = records.get(item_id)
        if record is None:
            raise ValueError(f"name correction lacks final N1 owner: {item_id}")
        relationship = analysis.get("relationship_scope", "")
        disclosure = analysis.get("disclosure_constraint", "")
        record.update(
            morphology=name_morphology(record["zh_form"], analysis),
            morphology_rationale=join_sentences(
                analysis.get("literal_elements", ""),
                analysis.get("notes", ""),
                analysis.get("allusion_or_resonance", ""),
            ),
            counterexamples=join_sentences(
                record["counterexamples"],
                f"称名范围：{relationship}" if relationship else "",
                f"披露边界：{disclosure}" if disclosure else "",
            ),
            uncertainty_confidence=name_uncertainty(analysis),
        )
    rows = sorted(records.values(), key=lambda row: int(row["item_id"].rsplit("-", 1)[1]))
    if len(rows) != 3296:
        raise ValueError(f"final N1 coverage drift: {len(rows)} != 3296")
    return rows


def main() -> int:
    additions, excluded = merge_additions()
    dispositions = merge_dispositions(additions, excluded)
    forms = merge_forms(excluded)
    corrections = merge_corrections()
    sources = merge_sources()
    n0 = merge_n0(additions, excluded)
    n1 = merge_n1(additions, excluded, corrections)

    outputs = {
        "m2-post-n0-candidate-dispositions-literary-ledger.jsonl": dispositions,
        "m2-post-n0-accepted-additions-literary-ledger.jsonl": additions,
        "m2-post-n0-accepted-forms-literary-ledger.jsonl": forms,
        "m2-post-n0-existing-item-corrections-literary-ledger.jsonl": corrections,
        "m2-post-n0-source-additions-literary-ledger.jsonl": sources,
        "m2-n0-final-producer-literary-ledger.jsonl": n0,
        "m2-n1-final-producer-literary-ledger.jsonl": n1,
        "m2-post-n0-form-retirements-literary-ledger.jsonl": [
            {
                "form_id": "FORM-000022",
                "item_id": "NOM-001038",
                "zh_form": "寻峦宗",
                "reason": "该表层的三个精确锚已由人物寻栾之名、宗门自称和连续指称排他校正为寻栾宗；旧字形只保留在底本与校勘历史中。",
                "producer_task_id": PRODUCER,
                "status": "producer-reviewed",
            }
        ],
    }
    for name, rows in outputs.items():
        write_jsonl(DISCOVERY / name, rows)

    report = {
        "producer_task_id": PRODUCER,
        "excluded_item_ids": sorted(excluded),
        "outputs": {
            name: {
                "rows": len(rows),
                "sha256": digest(DISCOVERY / name),
            }
            for name, rows in outputs.items()
        },
    }
    report_path = STAGING / "m2-20260831-consolidation-report.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
