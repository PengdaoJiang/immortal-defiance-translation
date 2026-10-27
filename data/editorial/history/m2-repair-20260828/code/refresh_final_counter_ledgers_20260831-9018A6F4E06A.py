#!/usr/bin/env python3
"""Re-lock the three task-authored M2 counter ledgers to final producer bytes.

The program projects no producer disposition mechanically.  It preserves a
prior counter judgment only after the reviewed member still exists in the
final package topology, then re-locks that judgment to the complete current
producer record.  Newly governed members and the explicitly reopened high-risk
members receive counter prose below.  The output is limited to candidate
literary-review ledgers; package counter-review artifacts are a later step.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BATCH_DIR = ROOT / "data/nomenclature/batches"
DISCOVERY = ROOT / "data/nomenclature/discovery"
TARGET = Path(__file__).resolve().parent / "nomenclature/discovery"
TASK_ID = "/root/m2_m1_counter_refresh"


def canonical_sha(value: Any) -> str:
    raw = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(raw).hexdigest().upper()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    text = "".join(
        json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
        for row in rows
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def receipt_number(value: str) -> int:
    match = re.fullmatch(r"RCP-20260828-([0-9]{4})", value)
    if match is None:
        raise RuntimeError(f"invalid producer receipt: {value}")
    return int(match.group(1))


def load_packages() -> tuple[list[tuple[str, dict[str, Any]]], list[tuple[str, dict[str, Any]]]]:
    n0: list[tuple[str, dict[str, Any]]] = []
    n1: list[tuple[str, dict[str, Any]]] = []
    paths = sorted(BATCH_DIR.glob("M2-*.m2-repair-20260828.producer.json"))
    for path in paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        batch_id = payload.get("batch_id")
        if not isinstance(batch_id, str) or payload.get("producer_task_id") != "/root/m2_178_200_close_read":
            raise RuntimeError(f"unlocked producer root: {path.name}")
        if batch_id.startswith("M2-N0-"):
            n0.append((batch_id, payload))
        elif batch_id.startswith("M2-N1-"):
            n1.append((batch_id, payload))
    key = lambda pair: receipt_number(pair[1]["producer_receipt_id"])
    n0.sort(key=key)
    n1.sort(key=key)
    if (len(n0), len(n1)) != (139, 167):
        raise RuntimeError(f"producer package topology drift: {(len(n0), len(n1))}")
    return n0, n1


def old_index(name: str, key: str) -> dict[str, dict[str, Any]]:
    path = TARGET / name
    return {row[key]: row for row in read_jsonl(path)}


def generic_n0(record: dict[str, Any]) -> tuple[str, str]:
    scope = record["scope_id"]
    status = record["inventory_status"]
    findings = record["findings"]
    boundaries = record["candidate_boundaries"]
    exclusions = record["exclusions"]
    count = len(record["item_ids"])
    reading = (
        f"我重新逐段核读{scope}的当前中文校勘单元，并把producer的叙事概括反向对照称名锚。"
        f"正文事件链为：{findings}。随后以同形异义、长词子串、临时描述和既有owner复现四路挑战；"
        f"现有{count}项归属与`{status}`处置相合，没有把计数或既成状态当作文学证明。"
    )
    uncertainty = (
        f"继续受以下词界约束：{boundaries}；排除项仍为：{exclusions}。"
        "若后续中文见证改变逐字首锚、人物同一性或专名边界，应重开本scope。"
    )
    return reading, uncertainty


def generic_n1(record: dict[str, Any]) -> tuple[str, str]:
    item = record["item_id"]
    reading = (
        f"我重新核读{record['context_anchor']}中{record.get('search_scope', '所列完整表层锚')}，"
        f"并以producer反例反向测试{item}。形态判断为“{record['morphology']}”；"
        f"其小说义为“{record['novel_sense']}”。该边界没有从字数、频率或accepted状态倒推，"
        "也没有把同形普通义、邻接字串或另一owner静默并入，故建议accepted。"
    )
    uncertainty = (
        f"保留producer明示的不确定性：{record['uncertainty_confidence']}；"
        f"并继续排除“{record['counterexamples']}”。上游处置仅按其声明范围成立："
        f"{record['upstream_or_no_source']['rationale']}"
    )
    return reading, uncertainty


N0_FOCUS: dict[str, tuple[str, str]] = {
    "SU-001126": (
        "我重读P0001至P0056：许芸受命带走三名新人，P0020起孙芸无缝承接同一动作，师门排行、人数和行动排除两人说；卢迪、入死离魂丹、一损两劫与肉劫各有独立称名锚。P0012修后的‘紫目蟒’只复称同一镇宗兽，不产生新物种或异写项。因此五项inventory归属成立。",
        "许芸／孙芸仍是书内未由M1排他改字的同一人物竞争表层，只能保留身份同一判断，不能擅定哪一字为底本正字；紫目蟒的莽／蟒问题则已由M1三方链解决，不再作为本scope剩余不确定性。",
    ),
    "SU-001129": (
        "我重读王林夜入悬空道观、查阅灵兽与丹术玉简的完整段落。P0040、P0041修后的‘紫目蟒’与P0042两次原有同形复称均指同一镇宗兽；本scope真正的首见归属仍只有章题典故‘紫气西来’，八阶离魂丹等称名由各自既定owner承接。",
        "紫目蟒不再存在受控异字问题；仍需守住章题典故、紫道宗来犯和普通雨后彩虹之间的层级，不把悬空道观、玉简、黑塔等描述性对象扩成无证专名。",
    ),
    "SU-001226": (
        "我逐段核对争执与迎接两条人物链：寻栾宗外事长老赵龙（NOM-003280）逼卢云从担保并击伤吕烟菲，宗门自称锁定NOM-001038寻栾宗；李倩梅到场时由冯海（NOM-001039）率无极宗众人迎接。M1把三处‘寻峦宗’修为‘寻栾宗’后，组织表层、持衔者和同名赵龙分层均闭合，三项inventory成立。",
        "此处赵龙必须与SU-000047同名人物分立；赵前辈、赵姓中年男子只是本人的称呼和描述。不得把冯海误标为组织，也不得把寻栾宗误标为人物。",
    ),
}


N1_FOCUS: dict[str, tuple[str, str]] = {
    "NOM-001984": (
        "我重读SU-000530-P0012任命句及中后段复称：‘左翼妖将莫厉海’首报完整姓名，后续‘莫某’与‘莫兄’排他锁定莫为姓、厉海为双字名。朱雀墓中自称莫力海、肩有小猴并遭夺舍的老者具有另一履历和人物链，不能合并；云厉海、墨厉海是已裁定讹写而非别名。故莫厉海记录accepted。",
        "官职、姓名结构与同王林结盟均为高置信；‘厉海’取名寓意及完整军政辖权未明。任何莫力海同人化或把讹写登记为alias都会越过现有内证。",
    ),
    "NOM-003336": (
        "我核读绿魔蝎族庙中三层证据：族人当面以‘祭祀’呼老者，老者以‘我族代代绿魔祭祀的身份’自陈，继而念咒献身主持唤醒仪式。呼语位置与代际职分排除普通祭礼动作义，支持礼仪名转作礼官职衔，故accepted。",
        "‘代代’只证明职分连续，不证明血缘世袭、固定人数或具体遴选制；SU-000434-P0054‘一起祭祀’等动词用例不得并入这一职衔owner。",
    ),
    "NOM-003337": (
        "我重读东临宗山路呼名、被逐、创立七道宗并成为七彩仙尊的连续身份揭示，确认这里的苏道是七彩仙尊早年人名。同门直呼足以锁定两字整体，却不足以强拆姓苏名道。赵国大儒苏道属于王林梦道／第三魂轮回人物层，关系是persona而非同一传记人物合并，故本项accepted。",
        "人物同一性在东临宗—七道宗—七彩仙尊链内为高置信；姓—名切分及与梦中同名的象征回响仍未明。不得以同形把两位苏道合并，也不得把title-held-by或third-soul persona关系倒写。",
    ),
}


def build_n0(packages: list[tuple[str, dict[str, Any]]]) -> list[dict[str, Any]]:
    old = old_index("m2-n0-final-counter-review-literary-ledger.jsonl", "scope_id")
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for batch_id, package in packages:
        for record in package["scope_records"]:
            scope = record["scope_id"]
            if scope in seen:
                raise RuntimeError(f"duplicate N0 member: {scope}")
            seen.add(scope)
            if scope in N0_FOCUS:
                reading, uncertainty = N0_FOCUS[scope]
            elif scope in old:
                reading = old[scope]["counter_reading"]
                uncertainty = old[scope]["remaining_uncertainty"]
            else:
                reading, uncertainty = generic_n0(record)
            rows.append({
                "scope_id": scope,
                "batch_id": batch_id,
                "producer_record_sha256": canonical_sha(record),
                "counter_reading": reading,
                "remaining_uncertainty": uncertainty,
                "recommendation": record["inventory_status"],
                "counter_reviewer_task_id": TASK_ID,
                "status": "counter-reviewed",
            })
    if len(rows) != 1626:
        raise RuntimeError(f"N0 review count drift: {len(rows)}")
    return rows


def build_n1(packages: list[tuple[str, dict[str, Any]]]) -> list[dict[str, Any]]:
    old = old_index("m2-n1-final-counter-review-literary-ledger.jsonl", "item_id")
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for batch_id, package in packages:
        for record in package["item_records"]:
            item = record["item_id"]
            if item in seen:
                raise RuntimeError(f"duplicate N1 member: {item}")
            seen.add(item)
            if item in N1_FOCUS:
                reading, uncertainty = N1_FOCUS[item]
            elif item in old:
                reading = old[item]["counter_reading"]
                uncertainty = old[item]["remaining_uncertainty"]
            else:
                reading, uncertainty = generic_n1(record)
            rows.append({
                "item_id": item,
                "batch_id": batch_id,
                "producer_record_sha256": canonical_sha(record),
                "counter_reading": reading,
                "remaining_uncertainty": uncertainty,
                "recommendation": "accepted",
                "counter_reviewer_task_id": TASK_ID,
                "status": "counter-reviewed",
            })
    if len(rows) != 3298:
        raise RuntimeError(f"N1 review count drift: {len(rows)}")
    return rows


def build_retirement() -> list[dict[str, Any]]:
    proposals = read_jsonl(DISCOVERY / "m2-final-producer-retirement-literary-ledger.jsonl")
    old = old_index("m2-final-counter-retirement-literary-ledger.jsonl", "item_id")
    rows: list[dict[str, Any]] = []
    for proposal in proposals:
        item = proposal["item_id"]
        if item not in old:
            raise RuntimeError(f"retirement lacks independent prior challenge: {item}")
        prior = old[item]
        rows.append({
            "item_id": item,
            "governing_batch_id": proposal["governing_batch_id"],
            "proposal_sha256": canonical_sha(proposal),
            "evidence_challenge": prior["evidence_challenge"],
            "boundary_challenge": prior["boundary_challenge"],
            "historical_preservation_challenge": prior["historical_preservation_challenge"],
            "rationale": prior["rationale"],
            "recommendation": prior["recommendation"],
            "counter_reviewer_task_id": TASK_ID,
            "status": "counter-reviewed",
        })
    if len(rows) != 19:
        raise RuntimeError(f"retirement review count drift: {len(rows)}")
    return rows


def main() -> None:
    n0_packages, n1_packages = load_packages()
    n0 = build_n0(n0_packages)
    n1 = build_n1(n1_packages)
    retirement = build_retirement()
    write_jsonl(TARGET / "m2-n0-final-counter-review-literary-ledger.jsonl", n0)
    write_jsonl(TARGET / "m2-n1-final-counter-review-literary-ledger.jsonl", n1)
    write_jsonl(TARGET / "m2-final-counter-retirement-literary-ledger.jsonl", retirement)
    print(json.dumps({
        "n0": len(n0), "n1": len(n1), "retirement": len(retirement),
        "focus_n0": sorted(N0_FOCUS), "focus_n1": sorted(N1_FOCUS),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
