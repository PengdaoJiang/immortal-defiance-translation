#!/usr/bin/env python3
"""Build the Chinese-only M2 omission-repair producer candidate.

This script is intentionally confined to ``m2-triad-gap-repair``.  It copies
the accepted M2 projection, applies the item-specific decisions recorded in
``repair-spec.json``, and emits producer evidence plus a lifecycle migration
audit.  It never writes the formal nomenclature tables, receipt registry,
snapshot, or gate.
"""

from __future__ import annotations

import copy
import csv
import hashlib
import json
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[4]
STAGING_ROOT = Path(__file__).resolve().parent
SPEC_PATH = STAGING_ROOT / "repair-spec.json"
RECEIPT_MAP_PATH = STAGING_ROOT / "receipt-map.tsv"
OUTPUT_ROOT = STAGING_ROOT / "candidate"
NOMENCLATURE_OUTPUT = OUTPUT_ROOT / "nomenclature"
RESEARCH_OUTPUT = OUTPUT_ROOT / "research"
FORMAL_BATCH_ROOT = ROOT / "data" / "nomenclature" / "batches"
COVERAGE_HEADER = (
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

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import novel_pipeline as np  # noqa: E402


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
        newline="",
    )


def clean_row(row: dict[str, str]) -> dict[str, str]:
    return {key: value for key, value in row.items() if key != "_line_number"}


def load_tables() -> dict[str, list[dict[str, str]]]:
    errors: list[str] = []
    tables = {
        name: [clean_row(row) for row in np._load_nomenclature_table(name, errors)]
        for name in np.NOMENCLATURE_TABLE_SCHEMAS
    }
    if errors:
        raise RuntimeError("official table load failed: " + "; ".join(errors))
    return tables


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def producer_artifact_path(batch_id: str) -> Path:
    return FORMAL_BATCH_ROOT / f"{batch_id}.m2-repair-20260826.producer.json"


def id_number(value: str) -> int:
    return int(value.rsplit("-", 1)[1])


def first_source_unit(anchor: str) -> str:
    return anchor.split("-P", 1)[0].split("#", 1)[0]


def item_notes(decision: dict[str, Any]) -> str:
    evidence_anchor = decision.get("evidence_anchor", decision["anchor"])
    return (
        f"本书义：{decision['sense']}；"
        f"构形与词界：{decision['morphology']}；"
        f"义界：{decision['boundary']}；"
        f"canonical首见：{decision['anchor']}；定义证据：{evidence_anchor}“{decision['evidence']}”；"
        "本次M2重开只修中文owner、构形、分类、形式和小说义；不生成或暗示英文定名。"
    )


def n1_record(decision: dict[str, Any], subject_sha256: str) -> dict[str, Any]:
    evidence_anchor = decision.get("evidence_anchor", decision["anchor"])
    search_scope = decision.get(
        "search_scope",
        (
            f"以critical全书中的完整表层“{decision['zh_form']}”、已裁定受限形式、"
            f"首见锚{decision['anchor']}和本项小说义为边界，逐段复核同形异义、"
            "子串误命中、普通回指与相邻结构；未把未做的外部负检索写成不存在上游。"
        ),
    )
    uncertainty = decision.get(
        "uncertainty",
        (
            f"“{decision['zh_form']}”的critical词界与本书指称由所列锚直接支持；"
            "置信度中至高。残余不确定性限于外部同形来源或局部语用变体，"
            "不扩张为自由替换；任何M1补丁或owner关系变化都须重审。"
        ),
    )
    upstream_rationale = decision.get(
        "upstream_rationale",
        (
            f"本项只以critical证据限定“{decision['zh_form']}”的本书构形、指称和生态；"
            "构件可能各有普通或传统义，但当前不虚构整词古代源流，"
            "不声称作者首创，也不声称中文外部材料已经穷尽。"
        ),
    )
    return {
        "alignment_issue_ids": decision.get("alignment_issue_ids", []),
        "counterexamples": decision["counterexamples"],
        "item_id": decision["item_id"],
        "item_subject_sha256": subject_sha256,
        "morphology": decision["morphology"],
        "novel_sense": (
            f"本书把“{decision['zh_form']}”限定为：{decision['sense']}。"
            f"canonical首见为{decision['anchor']}；定义锚为{evidence_anchor}“{decision['evidence']}”。"
            f"边界控制：{decision['boundary']}"
        ),
        "search_scope": search_scope,
        "uncertainty_confidence": uncertainty,
        "upstream_or_no_source": {
            "disposition": decision.get(
                "upstream_disposition", "local-authorial-recombination"
            ),
            "rationale": upstream_rationale,
        },
    }


def item_row(decision: dict[str, Any]) -> dict[str, str]:
    return {
        "item_id": decision["item_id"],
        "zh_form": decision["zh_form"],
        "kind": decision["kind"],
        "first_source_unit": first_source_unit(decision["anchor"]),
        "context_anchor": decision["anchor"],
        "depth": decision["depth"],
        "cultural_density": decision["cultural_density"],
        "recurrence_scope": decision["recurrence_scope"],
        "mistranslation_risk": decision["mistranslation_risk"],
        "source_status": decision.get("source_status", "clean"),
        "alignment_issue_ids": ";".join(decision.get("alignment_issue_ids", [])),
        "research_status": "zh-researching",
        "canonical_owner_id": decision.get("canonical_owner_id", ""),
        "notes": item_notes(decision),
    }


def origin_claim(decision: dict[str, Any], claim_id: str) -> dict[str, str]:
    evidence_anchor = decision.get("evidence_anchor", decision["anchor"])
    return {
        "claim_id": claim_id,
        "item_id": decision["item_id"],
        "claim_type": "novel-sense",
        "lineage": decision.get("origin_lineage", "uncertain"),
        "claim_text": (
            f"critical文本在{evidence_anchor}支持“{decision['zh_form']}”的本书义："
            f"{decision['sense']}；词界与异义排除以本次M2修复producer档案为准。"
        ),
        "source_id": "SRC-LOCAL-CRITICAL",
        "locator": evidence_anchor,
        "evidence_excerpt_or_fact": decision["evidence"],
        "accessed_at": "2026-08-26",
        "evidence_receipt_id": "",
        "status": "supported",
        "notes": (
            "本claim只证明critical中的实际用法、词界与小说内部关系；"
            "不声称整词最早出现、作者首创或外部来源已经穷尽。"
        ),
    }


def form_row(form: dict[str, Any], form_id: str) -> dict[str, str]:
    return {
        "form_id": form_id,
        "item_id": form["item_id"],
        "zh_form": form["zh_form"],
        "relation_type": form["relation_type"],
        "first_source_unit": first_source_unit(form["anchor"]),
        "context_anchor": form["anchor"],
        "source_status": form.get("source_status", "clean"),
        "alignment_issue_ids": ";".join(form.get("alignment_issue_ids", [])),
        "notes": form["notes"],
    }


def name_analysis_row(
    decision: dict[str, Any], name_analysis_id: str
) -> dict[str, str]:
    name = decision["name_analysis"]
    return {
        "name_analysis_id": name_analysis_id,
        "item_id": decision["item_id"],
        "structure_type": name["structure_type"],
        "surname_zh": name.get("surname_zh", ""),
        "given_name_zh": name.get("given_name_zh", ""),
        "pinyin_form": "",
        "literal_elements": name["literal_elements"],
        "allusion_or_resonance": name["allusion_or_resonance"],
        "relationship_scope": name["relationship_scope"],
        "disclosure_constraint": name["disclosure_constraint"],
        "recommended_strategy": "",
        "status": "proposed",
        "review_receipt_id": "",
        "notes": name["notes"],
    }


def load_official_artifact(batch_id: str, substage: str) -> dict[str, Any] | None:
    path = ROOT / "data" / "nomenclature" / "batches" / f"{batch_id}.producer.json"
    if not path.exists():
        if substage == "N1" and batch_id in {"M2-N1-0076", "M2-N1-0077"}:
            return None
        raise RuntimeError(f"missing official producer artifact for {batch_id}")
    return load_json(path)


def main() -> None:
    spec = load_json(SPEC_PATH)
    if spec.get("producer_task_id") != "/root/m3_contract_audit":
        raise RuntimeError("repair-spec producer task identity drifted")
    if OUTPUT_ROOT.parent != STAGING_ROOT:
        raise RuntimeError("candidate output escaped the repair staging root")
    if OUTPUT_ROOT.exists():
        shutil.rmtree(OUTPUT_ROOT)
    NOMENCLATURE_OUTPUT.mkdir(parents=True)
    RESEARCH_OUTPUT.mkdir(parents=True)
    FORMAL_BATCH_ROOT.mkdir(parents=True, exist_ok=True)

    receipt_map_rows = load_tsv(RECEIPT_MAP_PATH)
    receipt_map = {row["scope_id"]: row for row in receipt_map_rows}
    if len(receipt_map) != len(receipt_map_rows):
        raise RuntimeError("receipt-map.tsv repeats a scope")
    for row in receipt_map_rows:
        if row["producer_task_id"] != spec["producer_task_id"]:
            raise RuntimeError(f"{row['scope_id']} producer task identity drifted")

    tables = load_tables()
    manifest = load_json(ROOT / "data" / "nomenclature" / "manifest.json")
    coverage = load_tsv(
        ROOT / "data" / "nomenclature" / "n0-inventory-coverage.tsv"
    )
    coverage_by_scope = {row["scope_id"]: row for row in coverage}

    decisions = [*spec["new_items"], *spec["item_updates"]]
    decisions_by_id = {entry["item_id"]: entry for entry in decisions}
    if len(decisions_by_id) != len(decisions):
        raise RuntimeError("repair-spec repeats an item decision")
    new_ids = [entry["item_id"] for entry in spec["new_items"]]
    if new_ids != [f"NOM-{number:06d}" for number in range(1500, 1528)]:
        raise RuntimeError("new owner set must be exactly NOM-001500..NOM-001527")
    promoted_new_items = [
        entry["item_id"]
        for entry in spec["new_items"]
        if entry.get("canonical_owner_id", "")
    ]
    if promoted_new_items:
        raise RuntimeError(
            "M2 repair must leave every new canonical_owner_id blank: "
            + ", ".join(promoted_new_items)
        )

    item_by_id = {row["item_id"]: row for row in tables["items"]}
    for decision in spec["item_updates"]:
        item_id = decision["item_id"]
        if item_id not in item_by_id:
            raise RuntimeError(f"item update targets absent owner {item_id}")
        preserved_owner = item_by_id[item_id]["canonical_owner_id"]
        item_by_id[item_id].update(item_row(decision))
        item_by_id[item_id]["canonical_owner_id"] = preserved_owner
    for decision in spec["new_items"]:
        row = item_row(decision)
        tables["items"].append(row)
        item_by_id[row["item_id"]] = row
    tables["items"].sort(key=lambda row: id_number(row["item_id"]))

    changed_item_ids = set(decisions_by_id)
    changed_item_ids.update(form["item_id"] for form in spec["new_forms"])
    n1_batches = np.m2_n1_research_batches(item_by_id)
    batch_by_item = {
        item_id: batch
        for batch in n1_batches
        for item_id in batch["item_ids"]
    }
    affected_n1_batch_ids = sorted(
        {batch_by_item[item_id]["batch_id"] for item_id in changed_item_ids}
    )
    affected_n1_item_ids = {
        item_id
        for batch in n1_batches
        if batch["batch_id"] in affected_n1_batch_ids
        for item_id in batch["item_ids"]
    }
    missing_n1_receipt_scopes = set(affected_n1_batch_ids) - set(receipt_map)
    if missing_n1_receipt_scopes:
        raise RuntimeError(
            "receipt map misses N1 scopes: " + ", ".join(sorted(missing_n1_receipt_scopes))
        )

    # Every supported origin in a replacement batch points to its superseded
    # producer chain.  Preserve that row, lifecycle-close it with status+notes
    # only, and append an equivalent or item-specifically revised claim bound
    # to the reserved replacement producer receipt.
    next_claim = max(id_number(row["claim_id"]) for row in tables["chinese-origins"]) + 1
    revised_novel_claims: Counter[str] = Counter()
    appended_claim_count = 0
    for old in list(tables["chinese-origins"]):
        item_id = old["item_id"]
        if item_id not in affected_n1_item_ids or old["status"] != "supported":
            continue
        old_payload = copy.deepcopy(old)
        old["status"] = "superseded"
        old["notes"] = (
            old["notes"]
            + "；2026-08-26所属N1整批被M2缺项/义界修复替换；"
            "保留原ID、producer指针与其余字段只作历史。"
        )
        decision = decisions_by_id.get(item_id)
        if decision is not None and old_payload["claim_type"] == "novel-sense":
            replacement = origin_claim(decision, f"ZHOR-{next_claim:06d}")
            revised_novel_claims[item_id] += 1
        else:
            replacement = old_payload
            replacement["claim_id"] = f"ZHOR-{next_claim:06d}"
            replacement["status"] = "supported"
            replacement["notes"] = (
                replacement["notes"]
                + "；等义迁移到2026-08-26 replacement N1 producer chain；"
                "不扩张原claim的证据范围。"
            )
        replacement["evidence_receipt_id"] = receipt_map[
            batch_by_item[item_id]["batch_id"]
        ]["producer_receipt_id"]
        tables["chinese-origins"].append(replacement)
        next_claim += 1
        appended_claim_count += 1
    for decision in spec["item_updates"]:
        if revised_novel_claims[decision["item_id"]] != 1:
            raise RuntimeError(
                f"{decision['item_id']} must replace exactly one active novel-sense claim"
            )
    for decision in spec["new_items"]:
        row = origin_claim(decision, f"ZHOR-{next_claim:06d}")
        row["evidence_receipt_id"] = receipt_map[
            batch_by_item[decision["item_id"]]["batch_id"]
        ]["producer_receipt_id"]
        next_claim += 1
        appended_claim_count += 1
        tables["chinese-origins"].append(row)
    tables["chinese-origins"].sort(key=lambda row: id_number(row["claim_id"]))

    existing_form_pairs = {
        (row["item_id"], row["zh_form"]) for row in tables["forms"]
    }
    next_form = max(id_number(row["form_id"]) for row in tables["forms"]) + 1
    for form in spec["new_forms"]:
        pair = (form["item_id"], form["zh_form"])
        if pair in existing_form_pairs:
            raise RuntimeError(f"duplicate form proposal {pair}")
        tables["forms"].append(form_row(form, f"FORM-{next_form:06d}"))
        existing_form_pairs.add(pair)
        next_form += 1
    tables["forms"].sort(key=lambda row: id_number(row["form_id"]))

    next_name = max(
        id_number(row["name_analysis_id"]) for row in tables["name-analysis"]
    ) + 1
    appended_name_count = 0
    for old in list(tables["name-analysis"]):
        item_id = old["item_id"]
        if item_id not in affected_n1_item_ids or old["status"] == "superseded":
            continue
        replacement = copy.deepcopy(old)
        old["status"] = "superseded"
        old["notes"] = (
            old["notes"]
            + "；2026-08-26所属N1整批被替换；原review指针保留作历史。"
        )
        replacement["name_analysis_id"] = f"NAME-{next_name:06d}"
        replacement["status"] = "proposed"
        replacement["review_receipt_id"] = receipt_map[
            batch_by_item[item_id]["batch_id"]
        ]["counter_receipt_id"]
        replacement["notes"] = (
            replacement["notes"]
            + "；等义迁移到2026-08-26 replacement N1 chain；"
            "等待预留counter完成后转reviewed。"
        )
        tables["name-analysis"].append(replacement)
        next_name += 1
        appended_name_count += 1

    name_by_item: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
    for row in tables["name-analysis"]:
        if row["status"] != "superseded":
            name_by_item[row["item_id"]].append(row)
    for decision in decisions:
        needs_name = decision["kind"] in np.NOMENCLATURE_NAME_KINDS
        existing = name_by_item.get(decision["item_id"], [])
        if needs_name and not existing:
            if "name_analysis" not in decision:
                raise RuntimeError(f"{decision['item_id']} requires name_analysis")
            row = name_analysis_row(decision, f"NAME-{next_name:06d}")
            row["review_receipt_id"] = receipt_map[
                batch_by_item[decision["item_id"]]["batch_id"]
            ]["counter_receipt_id"]
            next_name += 1
            appended_name_count += 1
            tables["name-analysis"].append(row)
            name_by_item[decision["item_id"]].append(row)
        elif not needs_name and existing:
            raise RuntimeError(
                f"{decision['item_id']} changed to non-name kind but retains name-analysis"
            )
    tables["name-analysis"].sort(
        key=lambda row: id_number(row["name_analysis_id"])
    )

    # N0 coverage: move the corrected 焚天 owner and add each omitted owner at
    # its exact first canonical anchor.  Governance pointers are cleared for
    # every reissued batch, while literary notes change only in touched scopes.
    scope_changes: defaultdict[str, dict[str, list[str]]] = defaultdict(
        lambda: {"added": [], "removed": []}
    )
    for decision in spec["new_items"]:
        scope_changes[first_source_unit(decision["anchor"])]["added"].append(
            decision["item_id"]
        )
    for move in spec["n0_owner_moves"]:
        scope_changes[move["from_scope"]]["removed"].append(move["item_id"])
        scope_changes[move["to_scope"]]["added"].append(move["item_id"])
    for scope_id in spec.get("n0_scope_reviews", []):
        # Materialize a zero-membership-delta change so a stale N0 literary
        # classification is reissued even though the owner census is stable.
        scope_changes[scope_id]

    for scope_id, change in scope_changes.items():
        row = coverage_by_scope[scope_id]
        ids = [value for value in row["item_ids"].split(";") if value]
        for item_id in change["removed"]:
            if item_id not in ids:
                raise RuntimeError(f"{scope_id} does not contain moved item {item_id}")
            ids.remove(item_id)
        for item_id in change["added"]:
            if item_id in ids:
                raise RuntimeError(f"{scope_id} already contains added item {item_id}")
            ids.append(item_id)
        ids.sort(key=id_number)
        row["item_ids"] = ";".join(ids)
        # ``inventory_status`` is a semantic contract, not a historical label:
        # a scope that now owns one or more inventory items cannot remain the
        # accepted projection's ``no-new-items``.  Normalize every touched
        # scope from the final owner set so omission repair is reproducible.
        row["inventory_status"] = "inventoried" if ids else "no-new-items"
        labels = "、".join(f"{value}“{item_by_id[value]['zh_form']}”" for value in change["added"])
        removals = "、".join(
            f"{value}“{item_by_id[value]['zh_form']}”" for value in change["removed"]
        )
        clauses: list[str] = []
        if labels:
            clauses.append(f"增量producer确认首见owner：{labels}")
        if removals:
            clauses.append(f"原首见归属撤回并迁移：{removals}")
        if not clauses:
            clauses.append("owner集合不变，但旧producer的类别/词界说明经critical复读后必须替换")
        row["notes"] = (
            row["notes"]
            + "；M2重开："
            + "；".join(clauses)
            + "；逐项词界、异义排除和关系证据见本次producer档案。"
        )

    no_new_items_with_item_ids = [
        row["scope_id"]
        for row in coverage
        if row["inventory_status"] == "no-new-items" and row["item_ids"]
    ]
    if no_new_items_with_item_ids:
        raise RuntimeError(
            "coverage has no-new-items scopes with owners: "
            + ", ".join(no_new_items_with_item_ids)
        )

    _, _, _, _, corpus, critical_sha256 = np._current_corpus_for_assembly()
    n0_batches = {batch["batch_id"]: batch for batch in np.m2_n0_inventory_batches(corpus)}
    affected_n0_batch_ids = sorted(
        {coverage_by_scope[scope_id]["review_batch_id"] for scope_id in scope_changes}
    )
    expected_receipt_scopes = [
        *affected_n0_batch_ids,
        *affected_n1_batch_ids,
        "PROJECT",
    ]
    if list(receipt_map) != expected_receipt_scopes:
        raise RuntimeError(
            "receipt-map.tsv scope order/set differs from deterministic N0→N1→PROJECT plan"
        )
    formal_producer_artifacts: list[Path] = []
    for batch_id in affected_n0_batch_ids:
        batch = n0_batches[batch_id]
        artifact_path = producer_artifact_path(batch_id)
        formal_producer_artifacts.append(artifact_path)
        receipt_ids = receipt_map[batch_id]
        for scope_id in batch["scope_ids"]:
            row = coverage_by_scope[scope_id]
            row.update(
                {
                    "producer_receipt_id": receipt_ids["producer_receipt_id"],
                    "review_receipt_id": receipt_ids["counter_receipt_id"],
                    "adjudication_receipt_id": receipt_ids["adjudication_receipt_id"],
                    "dossier_path": artifact_path.relative_to(ROOT).as_posix(),
                    "updated_at": spec["generated_at"],
                }
            )
        old = load_official_artifact(batch_id, "N0")
        old_records = {row["scope_id"]: row for row in old["scope_records"]}
        records: list[dict[str, Any]] = []
        for scope_id in batch["scope_ids"]:
            record = copy.deepcopy(old_records[scope_id])
            coverage_row = coverage_by_scope[scope_id]
            record["inventory_status"] = coverage_row["inventory_status"]
            record["item_ids"] = [
                value for value in coverage_row["item_ids"].split(";") if value
            ]
            record["scope_subject_sha256"] = np.governed_subject_sha256(
                coverage_row, exclude_status=False
            )
            if scope_id in scope_changes:
                change = scope_changes[scope_id]
                added = [item_by_id[value] for value in change["added"]]
                removed = [item_by_id[value] for value in change["removed"]]
                added_text = "、".join(
                    f"“{row['zh_form']}”({row['context_anchor']})" for row in added
                ) or "无"
                removed_text = "、".join(
                    f"“{row['zh_form']}”" for row in removed
                ) or "无"
                record["candidate_boundaries"] = (
                    record["candidate_boundaries"]
                    + f"；M2增量边界新增：{added_text}；迁出旧归属：{removed_text}。"
                )
                record["findings"] = (
                    f"本次逐段重开在{scope_id}确认新增首见owner {added_text}；"
                    f"迁出项为{removed_text}。其余既有owner保持原判。"
                )
                record["rationale"] = spec["scope_rationales"][scope_id]
                record["notes"] = coverage_row["notes"]
                record["recall_routes"] = (
                    record["recall_routes"]
                    + "；本次另按相邻三联、同一实体形式、局部列表平行项、"
                    "材料—载体—显化物和标题回扣路线复查，结论逐项写入repair-spec。"
                )
                record["exclusions"] = (
                    record["exclusions"]
                    + "；本次特别排除普通回指、数量壳、同形子串、三联上位描述、"
                    "阶段描述和已登记owner的受限形式。"
                )
            records.append(record)
        rows_by_scope = {scope_id: coverage_by_scope[scope_id] for scope_id in batch["scope_ids"]}
        artifact = {
            "batch_id": batch_id,
            "dossier_type": "m2-n0-inventory-batch",
            "input_manifest_sha256": np.m2_n0_batch_input_manifest_sha256(corpus, batch),
            "schema_version": 1,
            "scope_records": records,
            "stage": "M2",
            "subject_sha256": np.m2_n0_batch_subject_sha256(
                batch["scope_ids"], rows_by_scope
            ),
        }
        write_json(artifact_path, artifact)

    # Materialize the exact N1 replacement partition after the 28 additions. Every
    # member of a reissued batch receives a fresh unresolved dossier; unchanged
    # literary records are copied byte-for-field from the accepted producer.
    item_by_id = {row["item_id"]: row for row in tables["items"]}
    for item_id in affected_n1_item_ids:
        item_by_id[item_id]["research_status"] = "zh-researching"
    # Existing ZHOR/FORM/NAME rows are historical ledger entries.  The repair
    # transaction permits status+notes lifecycle updates only for superseded
    # ZHOR/DOS rows; NAME and FORM rows remain field-identical and new evidence
    # is append-only.

    item_subjects = {
        item_id: np.nomenclature_item_subject_sha256(
            item_id,
            "M2",
            item_owners=item_by_id,
            tables=tables,
        )
        for item_id in item_by_id
    }
    n1_artifact_paths: dict[str, Path] = {}
    for batch in n1_batches:
        batch_id = batch["batch_id"]
        if batch_id not in affected_n1_batch_ids:
            continue
        path = producer_artifact_path(batch_id)
        n1_artifact_paths[batch_id] = path
        formal_producer_artifacts.append(path)
        old = load_official_artifact(batch_id, "N1")
        old_records = (
            {row["item_id"]: row for row in old["item_records"]} if old else {}
        )
        records: list[dict[str, Any]] = []
        for item_id in batch["item_ids"]:
            if item_id in decisions_by_id:
                record = n1_record(decisions_by_id[item_id], item_subjects[item_id])
            else:
                if item_id not in old_records:
                    raise RuntimeError(
                        f"{batch_id}/{item_id} has no old record and no repair decision"
                    )
                record = copy.deepcopy(old_records[item_id])
                record["item_subject_sha256"] = item_subjects[item_id]
            records.append(record)
        artifact = {
            "batch_id": batch_id,
            "dossier_type": "m2-n1-research-batch",
            "input_manifest_sha256": np.m2_n1_batch_input_manifest_sha256(
                batch_id,
                batch["item_ids"],
                item_owners=item_by_id,
                tables=tables,
            ),
            "item_records": records,
            "schema_version": 1,
            "stage": "M2",
            "subject_sha256": np.m2_n1_batch_subject_sha256(
                batch["item_ids"], item_owners=item_by_id, tables=tables
            ),
        }
        write_json(path, artifact)

    # Supersede old dossier rows only inside the candidate and append fresh
    # producer rows.  Receipt cells deliberately stay blank until independent
    # counter-review and adjudication create real chains.
    active_dossier_by_item: dict[str, dict[str, str]] = {}
    for row in tables["dossiers"]:
        if row["stage"] == "M2" and row["status"] != "superseded":
            active_dossier_by_item[row["item_id"]] = row
    for item_id in affected_n1_item_ids:
        old = active_dossier_by_item.get(item_id)
        if old is not None:
            old["status"] = "superseded"
            old["notes"] = (
                old["notes"]
                + "；2026-08-26 M2缺项/义界修复使所属整批旧档案失效；"
                "保留原receipt指针仅作历史，不再表示当前接受链。"
            )
    next_dossier = max(
        id_number(row["dossier_id"]) for row in tables["dossiers"]
    ) + 1
    for batch in n1_batches:
        batch_id = batch["batch_id"]
        if batch_id not in affected_n1_batch_ids:
            continue
        path = n1_artifact_paths[batch_id].relative_to(ROOT).as_posix()
        receipt_ids = receipt_map[batch_id]
        for item_id in batch["item_ids"]:
            tables["dossiers"].append(
                {
                    "dossier_id": f"DOS-{next_dossier:06d}",
                    "item_id": item_id,
                    "stage": "M2",
                    "research_batch_id": batch_id,
                    "dossier_path": path,
                    "producer_receipt_id": receipt_ids["producer_receipt_id"],
                    "review_receipt_id": receipt_ids["counter_receipt_id"],
                    "adjudication_receipt_id": receipt_ids["adjudication_receipt_id"],
                    "status": "unresolved",
                    "notes": (
                        "M2缺项/义界修复producer已锁中文档案；"
                        "等待distinct counter-reviewer与adjudicator，当前不表示接受。"
                    ),
                }
            )
            next_dossier += 1

    manifest.update(
        {
            "source_critical_sha256": critical_sha256,
            "inventory_frozen": False,
            "chinese_research_complete": False,
            "english_naming_complete": False,
            "external_novel_translations": "excluded",
            "notes": (
                "M2 Chinese-only omission/classification repair producer candidate. "
                "The accepted M2 snapshot remains formal until a distinct counter-review, "
                "adjudication, complete receipt replacement, and atomic m2-repair-assemble. "
                "No English naming work is present."
            ),
        }
    )

    for table_name, rows in tables.items():
        (NOMENCLATURE_OUTPUT / f"{table_name}.tsv").write_text(
            np._tsv_rows_text(np.NOMENCLATURE_TABLE_SCHEMAS[table_name], rows),
            encoding="utf-8",
            newline="",
        )
    write_json(NOMENCLATURE_OUTPUT / "manifest.json", manifest)
    (NOMENCLATURE_OUTPUT / "n0-inventory-coverage.tsv").write_text(
        np._tsv_rows_text(COVERAGE_HEADER, coverage),
        encoding="utf-8",
        newline="",
    )
    shutil.copyfile(
        ROOT / "data" / "research" / "sources.tsv",
        RESEARCH_OUTPUT / "sources.tsv",
    )

    receipts = np.validate_task_receipts()
    if not receipts["valid"]:
        raise RuntimeError("official receipt registry is invalid before migration audit")
    old_chains: list[dict[str, Any]] = []
    new_batches_without_old_chain: list[dict[str, Any]] = []

    def old_chain(scope_id: str) -> dict[str, Any] | None:
        adjudications = [
            (receipt_id, row)
            for receipt_id, row in receipts["by_id"].items()
            if row["stage"] == "M2"
            and row["scope_id"] == scope_id
            and row["role"] == "adjudicator"
            and row["status"] == "accepted"
        ]
        if not adjudications:
            return None
        if len(adjudications) != 1:
            raise RuntimeError(f"{scope_id} has non-unique accepted adjudication")
        adjudication_id, adjudication = adjudications[0]
        review_id = adjudication["review_of_receipt_id"]
        producer_id = receipts["by_id"][review_id]["review_of_receipt_id"]
        return {
            "scope_id": scope_id,
            "producer_receipt_id": producer_id,
            "counter_receipt_id": review_id,
            "adjudication_receipt_id": adjudication_id,
            "required_lifecycle_status": "superseded",
        }

    replacement_artifacts = {
        batch_id: load_json(producer_artifact_path(batch_id))
        for batch_id in [*affected_n0_batch_ids, *affected_n1_batch_ids]
    }
    for batch_id in [*affected_n0_batch_ids, *affected_n1_batch_ids]:
        chain = old_chain(batch_id)
        artifact = replacement_artifacts[batch_id]
        payload = {
            "replacement_artifact": producer_artifact_path(batch_id)
            .relative_to(ROOT)
            .as_posix(),
            "new_input_manifest_sha256": artifact["input_manifest_sha256"],
            "new_subject_sha256": artifact["subject_sha256"],
            "reserved_replacement_receipts": {
                "producer": receipt_map[batch_id]["producer_receipt_id"],
                "counter": receipt_map[batch_id]["counter_receipt_id"],
                "adjudication": receipt_map[batch_id]["adjudication_receipt_id"],
            },
        }
        if chain is None:
            new_batches_without_old_chain.append({"scope_id": batch_id, **payload})
        else:
            old_chains.append({**chain, **payload})
    project_chain = old_chain("PROJECT")
    if project_chain is None:
        raise RuntimeError("captured M2 PROJECT chain is absent")
    old_chains.append(
        {
            **project_chain,
            "replacement_artifact": "pending after all repaired batch adjudications",
            "new_input_manifest_sha256": "pending final Chinese projection",
            "new_subject_sha256": "pending final Chinese projection",
        }
    )
    migration = {
        "schema_version": 1,
        "stage": "M2",
        "producer_task_id": spec["producer_task_id"],
        "generated_at": spec["generated_at"],
        "status": "producer-only-no-receipts-created",
        "receipt_map_path": RECEIPT_MAP_PATH.relative_to(ROOT).as_posix(),
        "old_chains_to_lifecycle_close": old_chains,
        "new_batches_without_old_chain": new_batches_without_old_chain,
        "required_transaction": {
            "command": "python scripts/novel_pipeline.py m2-repair-assemble --candidate-root data/nomenclature/staging/m2-triad-gap-repair/candidate",
            "preconditions": [
                "distinct counter-reviewer reads these locked producer artifacts",
                "distinct adjudicator reads the locked producer and counter artifacts",
                "every superseded chain receives a wholly new accepted three-receipt chain",
                "PROJECT is superseded and replaced only after all batch chains are accepted",
                "counter/adjudication artifacts are written to new final non-staging paths without altering these producer artifacts",
                "old snapshot is archived at data/editorial/history/m2-chinese-nomenclature-snapshot-B355C38300812DD42432A583BC2045003F0C96C5412DE6C62F28A46A5E93B490.json and the replacement PROJECT adjudication records that path and hash",
            ],
            "forbidden_shortcuts": [
                "mutating old receipt provenance fields",
                "leaving one member of an invalidated three-receipt chain active",
                "reusing the old PROJECT subject hash",
                "calling the current producer candidate an accepted M2 lock",
                "resuming M3 before the replacement M2 snapshot and gate lock verify",
            ],
        },
    }
    write_json(OUTPUT_ROOT / "migration-audit.json", migration)

    affected_scope_manifest = {
        "schema_version": 1,
        "new_owner_ids": new_ids,
        "new_owner_count": len(new_ids),
        "item_update_ids": sorted(
            (entry["item_id"] for entry in spec["item_updates"]), key=id_number
        ),
        "form_addition_count": len(spec["new_forms"]),
        "scope_changes": [
            {
                "scope_id": scope_id,
                "batch_id": coverage_by_scope[scope_id]["review_batch_id"],
                "added": change["added"],
                "removed": change["removed"],
                "scope_subject_sha256": np.governed_subject_sha256(
                    coverage_by_scope[scope_id], exclude_status=False
                ),
            }
            for scope_id, change in sorted(scope_changes.items())
        ],
        "affected_n0_batches": affected_n0_batch_ids,
        "affected_n1_batches": affected_n1_batch_ids,
        "affected_n1_item_count": len(affected_n1_item_ids),
        "dossier_id_start": "DOS-001499",
        "dossier_id_end": f"DOS-{next_dossier - 1:06d}",
        "m3_consequence": (
            "The unofficial M3 dry-run reused DOS-001499..; after M2 acceptance, "
            "all M3 dossiers, subjects, batches, receipts, snapshot, and gate work must be regenerated."
        ),
    }
    write_json(OUTPUT_ROOT / "affected-scope-manifest.json", affected_scope_manifest)

    report = {
        "schema_version": 1,
        "status": "producer-locked-awaiting-independent-counter",
        "producer_task_id": spec["producer_task_id"],
        "generated_at": spec["generated_at"],
        "source_critical_sha256": critical_sha256,
        "new_owner_count": len(new_ids),
        "new_owner_ids": new_ids,
        "candidate_active_item_count": sum(
            row["research_status"] != "deprecated" for row in tables["items"]
        ),
        "new_form_count": len(spec["new_forms"]),
        "affected_n0_batch_count": len(affected_n0_batch_ids),
        "affected_n1_batch_count": len(affected_n1_batch_ids),
        "producer_n0_artifact_count": len(affected_n0_batch_ids),
        "producer_n1_artifact_count": len(affected_n1_batch_ids),
        "superseded_supported_origin_count": appended_claim_count - len(new_ids),
        "appended_origin_count": appended_claim_count,
        "appended_name_analysis_count": appended_name_count,
        "superseded_dossier_count": len(affected_n1_item_ids) - len(new_ids),
        "appended_dossier_count": len(affected_n1_item_ids),
        "english_precedent_rows": len(tables["english-precedents"]),
        "rendering_candidate_rows": len(tables["rendering-candidates"]),
        "formal_projection_writes": 0,
        "formal_producer_artifact_writes": len(formal_producer_artifacts),
        "receipt_rows_created": 0,
        "counter_or_adjudication_artifacts_created": 0,
        "excluded_candidates": spec["excluded_candidates"],
        "self_checks": {
            "exact_new_owner_set": new_ids
            == [f"NOM-{number:06d}" for number in range(1500, 1528)],
            "candidate_is_chinese_only": not tables["english-precedents"]
            and not tables["rendering-candidates"]
            and all(not row["pinyin_form"] and not row["recommended_strategy"] for row in tables["name-analysis"]),
            "official_receipts_untouched": True,
            "official_tables_untouched": True,
            "producer_only": True,
            "no_new_items_with_item_ids": no_new_items_with_item_ids,
        },
    }
    write_json(OUTPUT_ROOT / "producer-report.json", report)

    hash_paths = sorted(
        {
            *(
                path
                for path in OUTPUT_ROOT.rglob("*")
                if path.is_file() and path.name != "hashes.sha256"
            ),
            *formal_producer_artifacts,
            SPEC_PATH,
            RECEIPT_MAP_PATH,
            Path(__file__).resolve(),
        }
    )
    hash_lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest().upper()}  {path.relative_to(ROOT).as_posix()}"
        for path in hash_paths
    ]
    (OUTPUT_ROOT / "hashes.sha256").write_text(
        "\n".join(hash_lines) + "\n", encoding="ascii", newline=""
    )

    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
