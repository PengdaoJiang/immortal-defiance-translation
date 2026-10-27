from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
DISC = ROOT / "data" / "nomenclature" / "discovery"
P = DISC / "r1-20261004-items-1101-2200-external-screening.producer.md"
C1 = DISC / "r1-20261004-middle-positive-three.counter-review.md"
A1 = DISC / "r1-20261004-middle-positive-three.adjudication.md"
C2 = DISC / "r1-20261004-middle-r02-r04.counter-review.md"
A2 = DISC / "r1-20261004-middle-r02-r04.adjudication.md"
LOCKS = {
    P: "BAA673756F72F8FF7BE2D0DB0013EDC87CF66FA5F572D4DA66968FA78F5BF873",
    C1: "C1C3F1072F4EA962F540F50969CB213892DFF870D1301C9DA2A6989C3A19FEB3",
    A1: "6A81C7D032415C16EBE1637239EDE0CB51DD62B4B943A34E2AC96C7230C55353",
    C2: "49F8A441E637EB7DCEE177DCE8A9F9913F41A565F57DFB85B3BDFAFF46AA5DE7",
    A2: "422C8676C8FCCB70712CE30D72AD2B0B1EF24F890097F1BEC1D3D56EBF129541",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        return list(reader.fieldnames or []), list(reader)


def cells(line: str) -> list[str]:
    return [x.strip() for x in line.strip().strip("|").split("|")]


def ids(text: str) -> list[str]:
    return re.findall(r"NOM-\d{6}", text)


def parse_producer(text: str) -> tuple[dict[str, list[str]], dict[str, dict[str, str]]]:
    groups: dict[str, list[str]] = {}
    for m in re.finditer(r"^### (R\d{2}) .+?$([\s\S]*?)(?=^### |\Z)", text, re.M):
        group, body = m.group(1), m.group(2)
        if group not in {"R02", "R03", "R04", "R06", "R09"}:
            continue
        member_line = re.search(r"^完整成员：([^\n]+)", body, re.M)
        if not member_line:
            raise ValueError(f"producer has no complete member line for {group}")
        groups[group] = ids(member_line.group(1))

    rows: dict[str, dict[str, str]] = {}
    active = False
    for line in text.splitlines():
        if line.startswith("## 附录丙"):
            active = True
            continue
        if active and line.startswith("## "):
            break
        if not active or not line.startswith("| NOM-"):
            continue
        c = cells(line)
        if len(c) < 7:
            raise ValueError(f"bad producer input row: {line[:100]}")
        rows[c[0]] = {
            "item_id": c[0], "zh_form": c[1], "kind": c[2],
            "registered_anchor": c[3], "producer_membership": c[4],
            "source_group": c[5], "producer_local_use": " | ".join(c[6:]),
        }
    return groups, rows


def parse_c1(text: str) -> dict[str, dict]:
    out: dict[str, dict] = {}
    valid_keys = ("H3", "H", "Y", "G", "D", "Z", "R", "T", "X", "M")
    for line in text.splitlines():
        if not line.startswith("| NOM-"):
            continue
        c = cells(line)
        if len(c) < 4 or not re.fullmatch(r"NOM-\d{6}", c[0]):
            continue
        disp = " | ".join(c[3:])
        if "限挂" in disp:
            state = "retain-limited"
            head = re.split(r"[；。]", disp.split("限挂", 1)[1], maxsplit=1)[0]
            adopted = [k for k in valid_keys if re.search(rf"(?<![A-Z0-9]){k}(?![A-Z0-9])", head)]
            if not adopted:
                raise ValueError(f"cannot parse C1 adopted key: {c[0]} {disp}")
        elif c[3].startswith("撤"):
            state, adopted = "withdraw-this-screening-link", []
        else:
            raise ValueError(f"unclassified C1 row: {c[0]} {disp}")
        out[c[0]] = {
            "counterreview_local_use": c[2],
            "counterreview_disposition": disp,
            "disposition": state,
            "adopted_keys": adopted,
            "withdrawn_keys": withdrawn_c1_keys(c[0], c[3]),
        }
    return out


def withdrawn_c1_keys(item_id: str, text: str) -> list[str]:
    group_by_id = {
        "NOM-001756": "R03", "NOM-002062": "R03", "NOM-001941": "R03",
        "NOM-001188": "R06", "NOM-001253": "R06", "NOM-001273": "R06",
        "NOM-001370": "R06", "NOM-001198": "R09", "NOM-001798": "R09",
        "NOM-001829": "R09", "NOM-002173": "R09",
    }
    group = group_by_id.get(item_id)
    if item_id in {"NOM-001756", "NOM-002062"}:
        return ["R03:Y"]
    if item_id == "NOM-001188":
        return ["R06:D", "R06:Z", "R06:R", "R06:T"]
    if item_id == "NOM-001253":
        return ["R06:D", "R06:Z", "R06:R", "R06:T"]
    if item_id == "NOM-001273":
        return ["R06:T"]
    if item_id == "NOM-001370":
        return ["R06:D", "R06:Z", "R06:R", "R06:T"]
    if item_id == "NOM-001198":
        return ["R09:M"]
    if item_id in {"NOM-001798", "NOM-001829"}:
        return ["R09:X", "R09:M"]
    if item_id == "NOM-002173":
        return ["R09:M"]
    if item_id == "NOM-001941":
        return ["R03:screening-candidate-link"]
    if group and text.startswith("撤"):
        return [f"{group}:screening-candidate-link"]
    return []


def between(text: str, start: str, end: str) -> str:
    a = text.index(start)
    b = text.index(end, a + len(start))
    return text[a:b]


def md_table_rows(text: str) -> list[list[str]]:
    out = []
    for line in text.splitlines():
        if line.startswith("|") and "NOM-" in line:
            c = cells(line)
            if c and ids(c[0]):
                out.append(c)
    return out


def parse_c2(text: str) -> dict[str, dict]:
    out: dict[str, dict] = {}
    r02 = between(text, "## R02：26项", "## R04：保留的12项")
    keep = between(text, "## R04：保留的12项", "## R04：取消通挂的59项")
    drop = between(text, "## R04：取消通挂的59项", "## 1240→1062")
    for c in md_table_rows(r02):
        detail, limit = (c[1] if len(c) > 1 else ""), (c[2] if len(c) > 2 else "")
        for item in ids(c[0]):
            out[item] = {
                "counterreview_application": detail,
                "counterreview_limit": limit,
                "disposition": "retain-limited",
                "adopted_keys": ["R02:MOE-FIVE", "R02:HONGFAN-FIXED"],
            }
    for c in md_table_rows(keep):
        if len(c) < 3:
            raise ValueError(f"bad C2 R04 kept row: {c}")
        item = ids(c[0])[0]
        keys = ["R04:ORIGIN"]
        if item in {"NOM-001239", "NOM-001256", "NOM-001261"}:
            keys.append("R04:CAUSALITY")
        out[item] = {
            "counterreview_application": c[1],
            "counterreview_limit": c[2],
            "disposition": "retain-limited",
            "adopted_keys": keys,
        }
    for c in md_table_rows(drop):
        if len(c) < 2:
            raise ValueError(f"bad C2 R04 withdrawn row: {c}")
        for item in ids(c[0]):
            out[item] = {
                "counterreview_application": c[1],
                "counterreview_limit": "撤去R04本轮本源／因果泛挂；保留本书实际用义，不声称没有其他外源。",
                "disposition": "withdraw-this-screening-link",
                "adopted_keys": [],
                "withdrawn_screening_keys": ["R04:ORIGIN", "R04:CAUSALITY"],
            }
    return out


KEYS = {
    "R03:H": {
        "source_key": "MOE-SOUL-GENERAL", "source_id": "SRC-MOE-REVISED",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=5223&word=%3D%E9%AD%82；“魂”名1–3",
        "accessed_at": "2026-10-04", "lineage": "uncertain", "claim_type": "established-sense",
        "fact": "辞典列“魂”的精气、事物精神及神志等分义，说明一般魂义不等同于单一宗教分类。",
    },
    "R03:H3": {
        "source_key": "MOE-THREE-SOULS-SEVEN-PO", "source_id": "SRC-MOE-REVISED",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=98109&la=0&powerMode=0；https://dict.revised.moe.edu.tw/dictView.jsp?ID=144558&la=0&powerMode=0；“七魄”“三魂七魄”释义及所录书证",
        "accessed_at": "2026-10-04", "lineage": "daoist-religious", "claim_type": "established-sense",
        "fact": "辞典记载传统三魂七魄格局及七魄名目，可作七彩三魂结构的有限背景；不提供小说各魂职责。",
    },
    "R03:Y": {
        "source_key": "MOE-YUANSHEN", "source_id": "SRC-MOE-REVISED",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=164942&la=0&powerMode=0；“元神”义2并对照义1",
        "accessed_at": "2026-10-04", "lineage": "daoist-religious", "claim_type": "established-sense",
        "fact": "辞典所列道家语域包括人的灵魂义；其所录文学书证已见摄取、离体表达。",
    },
    "R03:G": {
        "source_key": "MOE-SHENSHI", "source_id": "SRC-MOE-REVISED",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=131522&la=0&powerMode=0；“神识”释义",
        "accessed_at": "2026-10-04", "lineage": "uncertain", "claim_type": "established-sense",
        "fact": "辞典释义提供与轮回有关的心识背景；仅作词义对照，不支持小说投射、扫描、读忆或保命机制。",
    },
    "R06:D": {
        "source_key": "MOE-DAOHAO", "source_id": "SRC-MOE-REVISED",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=43146&la=0&powerMode=0；“道号”义1–2",
        "accessed_at": "2026-10-04", "lineage": "daoist-religious", "claim_type": "established-sense",
        "fact": "辞典记修道者法号／别号及泛指别号；姓名与号可以并存。",
    },
    "R06:Z": {
        "source_key": "MOE-ZI-HONORIFIC", "source_id": "SRC-MOE-REVISED",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=9426&la=0&powerMode=0；“子”名8并对照其他义",
        "accessed_at": "2026-10-04", "lineage": "uncertain", "claim_type": "established-sense",
        "fact": "“子”可作男子美称构件但并非道教专属；不证明特定人物的姓氏边界或授号史。",
    },
    "R06:R": {
        "source_key": "MOE-ZHENREN", "source_id": "SRC-MOE-REVISED",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=113554&ver=4；“真人”第四版义1",
        "accessed_at": "2026-10-04", "lineage": "daoist-religious", "claim_type": "established-sense",
        "fact": "“真人”有得道者及泛称道士的传统称谓义；只支持称谓中心或明确短称关系。",
    },
    "R06:T": {
        "source_key": "MOE-TIANZUN", "source_id": "SRC-MOE-REVISED",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=53342&la=0&powerMode=0；“天尊”释义",
        "accessed_at": "2026-10-04", "lineage": "daoist-religious", "claim_type": "established-sense",
        "fact": "辞典记录道教高贵天神尊称背景；不证明小说空劫、大尊、金尊、虚天尊、跃天尊及大天尊阶梯。",
    },
    "R09:X": {
        "source_key": "MOE-XIAN", "source_id": "SRC-MOE-REVISED",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=7080&la=0&powerMode=0；“仙”S11",
        "accessed_at": "2026-10-03", "lineage": "uncertain", "claim_type": "established-sense",
        "fact": "继承realm-culture-five已核“仙”的修炼长生／超俗及仙属构件背景；不认证小说族属、血统、器物等级或机制。",
    },
    "R09:M": {
        "source_key": "MOE-MO", "source_id": "SRC-MOE-REVISED",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=1051&la=0&powerMode=0；“魔”S12",
        "accessed_at": "2026-10-03", "lineage": "uncertain", "claim_type": "established-sense",
        "fact": "继承realm-culture-five已核“魔”的修道障害、鬼怪及文学神秘／可怕语感分义；不将妖与魔等同。",
    },
    "R02:MOE-FIVE": {
        "source_key": "MOE-FIVE-ELEMENTS", "source_id": "SRC-MOE-REVISED",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=159597&la=0&powerMode=0；“五行”释义1",
        "accessed_at": "2026-10-04", "lineage": "modern", "claim_type": "established-sense",
        "fact": "辞典列水、火、木、金、土及传统五行总体背景，并有生克义；不裁定小说具体对象如何运行生克。",
    },
    "R02:HONGFAN-FIXED": {
        "source_key": "WIKISOURCE-HONGFAN-OLDID-10641192", "source_id": None,
        "locator": "https://zh.wikisource.org/w/index.php?oldid=10641192&title=%E5%B0%9A%E6%9B%B8/%E6%B4%AA%E7%AF%84；《尚书／洪范》“一、五行”段",
        "accessed_at": "2026-10-04", "lineage": "classical", "claim_type": "established-sense",
        "fact": "固定版电子录文列水、火、木、金、土，并见“水曰润下”等文本；只核本段录文，不用页面附注的年代或异文考证。",
    },
    "R04:ORIGIN": {
        "source_key": "MOE-BENYUAN", "source_id": "SRC-MOE-REVISED",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=17138&la=0&powerMode=0；“本源”释义1–2及所附中文书证",
        "accessed_at": "2026-10-04", "lineage": "classical", "claim_type": "established-sense",
        "fact": "辞典支持水流源头及比喻根本／起源两义；不证明小说本源机制、境界制度或作者直接借用古籍。",
    },
    "R04:CAUSALITY": {
        "source_key": "MOE-YINGGUO", "source_id": "SRC-MOE-REVISED",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=156160&la=0&powerMode=0；“因果”释义1–3",
        "accessed_at": "2026-10-04", "lineage": "uncertain", "claim_type": "established-sense",
        "fact": "辞典并列一般原因—结果、佛教义及缘由义；仅作防误读对照，不断言小说术法采用佛教业果机制。",
    },
}


def make_claim(ref: str, item: str, ctype: str, lineage: str, claim_text: str,
               source_id: str | None, source_key: str, locator: str, evidence: str,
               accessed: str, notes: str, limit: str) -> dict:
    return {
        "projection_ref": ref, "claim_id": None, "item_id": item,
        "claim_type": ctype, "lineage": lineage, "claim_text": claim_text,
        "source_id": source_id, "source_key": source_key, "locator": locator,
        "evidence_excerpt_or_fact": evidence, "accessed_at": accessed,
        "evidence_receipt_id": "", "status": "proposed",
        "applicable_members": [item], "member_limits": [{"input_id": item, "limit": limit}],
        "notes": notes,
    }


def main() -> None:
    for path, expected in LOCKS.items():
        actual = digest(path)
        if actual != expected:
            raise SystemExit(f"locked hash mismatch: {path}; expected {expected}; got {actual}")
    producer, c1text, c2text = map(lambda p: p.read_text(encoding="utf-8"),
                                   (P, C1, C2))
    groups, p_rows = parse_producer(producer)
    review1, review2 = parse_c1(c1text), parse_c2(c2text)
    ids1 = groups["R03"] + groups["R06"] + groups["R09"]
    ids2 = groups["R02"] + groups["R04"]
    all_ids = ids1 + ids2
    if (len(ids1), len(ids2), len(all_ids), len(set(all_ids))) != (232, 97, 329, 329):
        raise ValueError("producer member counts are not 232 + 97 unique inputs")
    if set(review1) != set(ids1) or set(review2) != set(ids2):
        raise ValueError("C member set does not exactly match producer group membership")
    for item in all_ids:
        expected_group = next(g for g, members in groups.items() if item in members)
        if item not in p_rows or p_rows[item]["source_group"] != expected_group:
            raise ValueError(f"producer row/group mismatch for {item}")

    adopt1 = [i for i in ids1 if review1[i]["disposition"] == "retain-limited"]
    drop1 = [i for i in ids1 if review1[i]["disposition"] != "retain-limited"]
    adopt2 = [i for i in ids2 if review2[i]["disposition"] == "retain-limited"]
    drop2 = [i for i in ids2 if review2[i]["disposition"] != "retain-limited"]
    if (len(adopt1), len(drop1)) != (127, 105):
        raise ValueError("C1 disposition count mismatch")
    if (sum(i in adopt2 for i in groups["R02"]),
        sum(i in adopt2 for i in groups["R04"]),
        sum(i in drop2 for i in groups["R04"])) != (26, 12, 59):
        raise ValueError("C2 disposition count mismatch")

    source_header, source_rows = read_tsv(ROOT / "data" / "research" / "sources.tsv")
    sources = {r["source_id"]: r for r in source_rows}
    source_evidence = {}
    for key, info in KEYS.items():
        record = dict(info)
        if info["source_id"] == "SRC-MOE-REVISED":
            record["version"] = "登记来源为台湾教育部《重编国语辞典修订本》2021；对应具体词条URL与本次访问日单列。"
            record["qualification"] = "institutional authoritative dictionary; only the cited Chinese lexical sense is supported, not the novel's full referent or mechanism."
        if info["source_id"] is None:
            record["version"] = "固定oldid=10641192；页面标示版本日期2026-09-27。"
            record["qualification"] = "公开电子录文，非校勘定本；未核书影；只支持该固定版正文所见，不支持年代、异文或最早出处判断。"
            record["registry_action"] = "unnumbered-suggested-row"
            record["suggested_source_registry_row"] = {
                "source_id": None, "tier": "primary-source", "language": "zh",
                "source_kind": "classical-text", "authority_level": "primary",
                "title": "《尚书／洪范》固定版电子录文（oldid=10641192）",
                "publisher_or_owner": "维基文库",
                "locator": info["locator"].split("；", 1)[0],
                "accessed_at": "2026-10-04",
                "allowed_use": "只核固定版录文的五行列举和该段文字；不作校勘本或最早出处。",
                "notes": "页面标示版本日期2026-09-27；公开电子录文、未核书影；不得分配新SRC号。",
            }
        else:
            if info["source_id"] not in sources:
                raise ValueError(f"unregistered source id {info['source_id']}")
            record["registry_action"] = "reuse-existing-row-read-only"
            record["existing_registry_row"] = sources[info["source_id"]]
        canonical_key = record["source_key"]
        if canonical_key in source_evidence:
            raise ValueError(f"duplicate canonical source key: {canonical_key}")
        source_evidence[canonical_key] = record
    local_source = {
        "source_key": "LOCAL-CRITICAL-D758", "source_id": "SRC-LOCAL-CRITICAL",
        "locator": "build/zh-critical.txt; member-specific paragraph/source-unit anchor",
        "version_sha256": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
        "accessed_at": "2026-10-04",
        "qualification": "project-authority local corpus generated from immutable baseline and governed patches; not external provenance.",
        "existing_registry_row": sources["SRC-LOCAL-CRITICAL"],
    }

    # The listed references are source-chain context on seed members, never IDs to attach to these 329 inputs.
    reference_ids = [
        "ZHOR-003878", "ZHOR-003917", "ZHOR-006160",
        "ZHOR-001411", "ZHOR-001413", "ZHOR-001849", "ZHOR-001851",
        "ZHOR-005654", "ZHOR-005656", "ZHOR-002711", "ZHOR-002712",
        "ZHOR-006114", "ZHOR-006115", "ZHOR-004393", "ZHOR-005160",
        "ZHOR-007185", "ZHOR-006570", "ZHOR-002697", "ZHOR-003772",
    ]
    formal_origin_path = ROOT / "data" / "nomenclature" / "chinese-origins.tsv"
    staged_origin_path = ROOT / "build" / "staging" / "m2-repair-20260828-candidate" / "nomenclature" / "chinese-origins.tsv"
    _, formal_origins = read_tsv(formal_origin_path)
    _, staged_origins = read_tsv(staged_origin_path)
    historical_rows = {}
    for row in formal_origins + staged_origins:
        if row["claim_id"] in set(reference_ids) | {"ZHOR-003879"}:
            historical_rows[row["claim_id"]] = row
    ref_dispositions = {
        "ZHOR-003878": "Old CTEXT locator returned 403 in C2; retain its row for its original owner, use the fixed-version unnumbered suggestion for this batch.",
        "ZHOR-003917": "Do not carry unsupported water-deity/property-dictionary clauses; original owner NOM-002055 is outside scope and unchanged.",
        "ZHOR-006160": "Narrow dictionary fact rechecked; do not copy its old supported status to new member rows.",
        "ZHOR-001411": "Historical predecessor on NOM-001276; not copied or reactivated.",
        "ZHOR-001413": "Historical predecessor on NOM-001277; not copied or reactivated.",
        "ZHOR-001849": "Limited H3 source reference for NOM-001276; not attached to a new owner.",
        "ZHOR-001851": "Limited H3 source reference for NOM-001277; not attached to a new owner.",
        "ZHOR-005654": "Limited H3 source reference on NOM-001276; not copied to other member IDs.",
        "ZHOR-005656": "Limited H3 source reference on NOM-001277; not copied to other member IDs.",
        "ZHOR-002711": "Limited dictionary reference on NOM-000221; rechecked, old status not copied.",
        "ZHOR-002712": "The cited page was not read in C1; its internal-alchemy extension is not adopted.",
        "ZHOR-006114": "Limited dictionary reference on NOM-000048; rechecked, old status not copied.",
        "ZHOR-006115": "The cited CBETA page was inaccessible in C1; it is not adopted.",
        "ZHOR-004393": "Limited dictionary reference on NOM-002492; rechecked, old status not copied.",
        "ZHOR-005160": "Limited dictionary reference on NOM-003161; rechecked, old status not copied.",
        "ZHOR-007185": "Limited dictionary reference on NOM-001862; rechecked, old status not copied.",
        "ZHOR-006570": "Limited dictionary reference on NOM-000537; rechecked, old status not copied.",
        "ZHOR-002697": "Limited root/source lexical evidence rechecked; new target rows remain proposed.",
        "ZHOR-003772": "General/Buddhist lexical distinction rechecked; no Buddhist mechanism claim is carried.",
        "ZHOR-003879": "A1 adopts C1's exact correction for NOM-002024; the old candidate sentence is specifically superseded by the formal writer.",
    }
    historical_claim_refs = [
        {"claim_id": claim_id, "existing_row": historical_rows.get(claim_id),
         "disposition": ref_dispositions[claim_id], "copied_as_active": False}
        for claim_id in reference_ids + ["ZHOR-003879"]
    ]
    if historical_rows.get("ZHOR-003879", {}).get("item_id") != "NOM-002024":
        raise ValueError("expected ZHOR-003879 as the corrected NOM-002024 staging row")

    overrides = {
        "NOM-002024": {
            "kind": "local-evidence-correction",
            "replacement_text": "仙卫之术模仿古神、偏重肉身，与封印仆从之法有别（878P1—4）；塔山的仙卫之术虽将元神融散于体内，仍有神智（940P10）。",
            "additional_local_locators": ["SU-000878-P0001—P0004", "SU-000940-P0010", "SU-000638-P0053（辅助）"],
            "supersede_old_candidate_claim_ids": ["ZHOR-003879"],
            "limits": "Y仅作元神词义背景；炼制、忠诚、神智法则及成功／失败产物状态均按各处小说叙述。",
        },
        "NOM-001240": {
            "kind": "historical-short-form-constraint",
            "replacement_text": "“雷本源”保留历史ID与用例，作为NOM-001062雷属性修炼根源概念的语境短称；不同持有者、成熟阶段与力量实例分别记录，不合为同一份力量。普通雷、雷池、雷龙、雷系修士及单道伴随雷不因含“雷”自动并入；明确追溯本源不等于已得成熟本源。",
            "cross_batch_dependency": "NOM-001062",
            "item_lifecycle_action": "preserve existing deprecated/history-only; do not reactivate NOM-001240",
            "limits": "沿本批裁稿所列历史链和限制消费；不改变kind、owner、anchor、姓名结构或正式状态。",
        },
        "NOM-001164": {"kind": "specialized-followup", "external_followup": "天人五衰词族；本批撤本源／因果泛挂，不声称此背景已完成。"},
        "NOM-001614": {"kind": "specialized-followup", "external_followup": "呼风唤雨语式／母术；本批撤本源／因果泛挂，不声称该词族外证已完成。"},
        "NOM-001734": {"kind": "specialized-followup", "external_followup": "轮回词族；本批撤本源／因果泛挂，不声称轮回背景已完成。"},
        "NOM-001962": {"kind": "specialized-followup", "external_followup": "阴阳词族；本批撤本源／因果泛挂，不声称阴阳背景已完成。"},
        "NOM-001253": {
            "kind": "source-key-correction", "adopted_candidate_keys": ["R09:X"],
            "withdrawn_candidate_keys": ["R06:D", "R06:Z", "R06:R", "R06:T"],
            "limits": "只挂仙字成分背景；整名及身份史不由天尊辞书证明，词形/kind/owner/首锚不变。",
        },
    }

    claims: list[dict] = []
    inputs: list[dict] = []
    for item in all_ids:
        p = p_rows[item]
        group = p["source_group"]
        c = review1[item] if item in review1 else review2[item]
        adopted = list(c["adopted_keys"])
        withdrawn = list(c.get("withdrawn_keys", c.get("withdrawn_screening_keys", [])))
        override = overrides.get(item)
        if override and override.get("withdrawn_candidate_keys"):
            withdrawn = list(override["withdrawn_candidate_keys"])
        if c["disposition"] == "withdraw-this-screening-link" and not withdrawn:
            withdrawn = [f"{group}:screening-candidate-link"]
        adopted_candidate_keys = list((override or {}).get("adopted_candidate_keys", []))
        if not adopted_candidate_keys:
            adopted_candidate_keys = [f"{group}:{key}" if group in {"R03", "R06", "R09"} else key for key in adopted]
        adopted_source_keys = []
        for candidate_key in adopted_candidate_keys:
            if candidate_key not in KEYS:
                raise ValueError(f"unresolved adopted candidate key {candidate_key} on {item}")
            canonical_key = KEYS[candidate_key]["source_key"]
            if canonical_key not in adopted_source_keys:
                adopted_source_keys.append(canonical_key)
        limit = c.get("counterreview_disposition", c.get("counterreview_limit", ""))
        c_local = c.get("counterreview_local_use", c.get("counterreview_application", ""))
        local_text = p["producer_local_use"]
        if override and override.get("replacement_text"):
            local_text = override["replacement_text"]
        else:
            local_text = f"{local_text}；反审／裁定限义：{limit}"
        anchor = p["registered_anchor"]
        unit = (re.match(r"(SU-\d{6})", anchor) or [None, ""])[1]
        additional = list((override or {}).get("additional_local_locators", []))
        local_locator = anchor
        if item == "NOM-002024":
            local_locator = "SU-000878-P0001—P0004；SU-000940-P0010；SU-000638-P0053（辅助）"
        local_ref = f"local|{item}"
        claims.append(make_claim(
            local_ref, item, "novel-sense", "uncertain",
            f"本书局部用义：{local_text}", "SRC-LOCAL-CRITICAL", "LOCAL-CRITICAL-D758",
            local_locator,
            f"当前critical局部锚 {local_locator}；书内意义为P/C锁稿摘要，不冒充逐字引文。",
            "2026-10-04",
            "建议status仅为proposed；既有supported行和旧ledger状态不自动复活。"
            + (" 该历史/deprecated输入不得据此恢复active。" if item == "NOM-001240" else ""),
            limit,
        ))
        ext_refs = []
        for full_key in adopted_source_keys:
            info = source_evidence[full_key]
            member_limit = limit
            if override and override.get("limits"):
                member_limit = f"{member_limit}；A限改：{override['limits']}"
            if item == "NOM-001240":
                member_limit += "；历史短形用法，不恢复active；NOM-001062是本批外依赖。"
            ref = f"external|{item}|{full_key}"
            claims.append(make_claim(
                ref, item, info["claim_type"], info["lineage"],
                f"来源限义：{info['fact']}；只提供该成员对应的词义构件背景，不证明整名、制度或小说机制的外部来源。",
                info["source_id"], full_key, info["locator"], info["fact"], info["accessed_at"],
                f"本书适用：{c_local}。外证限度按该成员裁定逐项保留；不沿用旧claim ID或旧supported状态。",
                member_limit,
            ))
            ext_refs.append(ref)
        inputs.append({
            "input_id": item,
            "producer_source_group": group,
            "producer_input_membership": p["producer_membership"],
            "identity_witness": {
                "zh_form": p["zh_form"], "kind": p["kind"],
                "producer_registered_anchor": anchor,
                "first_source_unit": unit, "context_anchor": anchor,
                "identity_change": False, "identity_or_owner_mutations": [],
            },
            "screening_key": group, "disposition": c["disposition"],
            "adopted_candidate_keys": adopted_candidate_keys,
            "adopted_source_keys": adopted_source_keys,
            "withdrawn_candidate_keys": withdrawn,
            "producer_local_use": p["producer_local_use"],
            "counterreview_local_application": c_local,
            "counterreview_limit_and_disposition": limit,
            "adjudication_override": override,
            "special_external_followup": (override or {}).get("external_followup"),
            "cross_batch_dependency": (override or {}).get("cross_batch_dependency"),
            "negative_claim_made": False,
            "explicitly_withdrawn_old_claim_ids": list((override or {}).get("supersede_old_candidate_claim_ids", [])),
            "historical_claims_are_not_reactivated": True,
            "claim_proposal_refs": [local_ref] + ext_refs,
            "local_claim_locator": local_locator,
            "additional_local_locators": additional,
        })

    if len({c["projection_ref"] for c in claims}) != len(claims):
        raise ValueError("duplicate projection claim reference")
    if any(c["claim_id"] is not None or c["status"] != "proposed" or c["evidence_receipt_id"] != "" for c in claims):
        raise ValueError("a proposed row has an ID, non-proposed status, or a receipt")
    screening_key_catalog = {
        "R02:screening-candidate-link": "Producer R02 proposed shared five-elements/Hongfan link, withdrawn as an unqualified candidate association where adjudication says so.",
        "R03:screening-candidate-link": "Producer R03 broad soul/Yuan-shen/Shen-shi candidate group, withdrawn where adjudication says so; not a source-registry row or claim ID.",
        "R06:screening-candidate-link": "Producer R06 broad title/name candidate group, withdrawn where adjudication says so; not a source-registry row or claim ID.",
        "R09:screening-candidate-link": "Producer R09 X/M candidate group, withdrawn where adjudication says so; not a source-registry row or claim ID.",
    }
    candidate_key_catalog = {
        alias: {
            "resolved_source_key": info["source_key"],
            "source_id": info["source_id"],
            "rule": "Adopted proposal rows use resolved_source_key; a withdrawn alias records rejection of this member-to-source link only, not absence of an upstream source.",
        }
        for alias, info in KEYS.items()
    }
    available_keys = set(source_evidence) | {"LOCAL-CRITICAL-D758"}
    for claim in claims:
        if claim["source_key"] not in available_keys:
            raise ValueError(f"dangling source key: {claim['source_key']}")
        if claim["source_id"] is not None and claim["source_id"] not in sources:
            raise ValueError(f"unresolved source_id: {claim['source_id']}")
        if claim["source_id"] is None and source_evidence[claim["source_key"]]["registry_action"] != "unnumbered-suggested-row":
            raise ValueError(f"unassigned source_id without source suggestion: {claim['source_key']}")
    for input_row in inputs:
        if any(k not in source_evidence for k in input_row["adopted_source_keys"]):
            raise ValueError(f"unresolved adopted source key on {input_row['input_id']}")
        if any(k not in candidate_key_catalog for k in input_row["adopted_candidate_keys"]):
            raise ValueError(f"unresolved adopted candidate key on {input_row['input_id']}")
        if any(k not in candidate_key_catalog and k not in screening_key_catalog for k in input_row["withdrawn_candidate_keys"]):
            raise ValueError(f"unresolved withdrawn candidate key on {input_row['input_id']}")
    if any(i["input_id"] != "NOM-002024" and i["explicitly_withdrawn_old_claim_ids"] for i in inputs):
        raise ValueError("an old claim not explicitly superseded by A/C was listed")
    if any(i["input_id"] == "NOM-002024" and i["explicitly_withdrawn_old_claim_ids"] != ["ZHOR-003879"] for i in inputs):
        raise ValueError("NOM-002024 correction row missing")
    if any("NOM-003338" <= x <= "NOM-003340" for x in all_ids):
        raise ValueError("reserved NOM ID used")
    if any(f"ZHOR-{n:06d}" in json.dumps(claims, ensure_ascii=False) for n in range(7199, 7208)):
        raise ValueError("reserved ZHOR ID used")

    formal_targets = [r for r in formal_origins if r["item_id"] in set(all_ids)]
    staged_targets = [r for r in staged_origins if r["item_id"] in set(all_ids)]
    formal_status = Counter(r["status"] for r in formal_targets)
    staged_status = Counter(r["status"] for r in staged_targets)
    formal_sources = Counter(r["source_id"] for r in formal_targets)
    staged_sources = Counter(r["source_id"] for r in staged_targets)
    if set(formal_sources) - {"SRC-LOCAL-CRITICAL"} or set(staged_sources) - {"SRC-LOCAL-CRITICAL"}:
        raise ValueError("existing target claims include an unexpected external source; inspect before transfer")

    source_refs = [
        {"claim_id": claim_id, "existing_row": historical_rows.get(claim_id),
         "disposition": ref_dispositions[claim_id], "copied_as_active": False}
        for claim_id in reference_ids + ["ZHOR-003879"]
    ]
    source_registry_rows = [sources[k] for k in ("SRC-LOCAL-CRITICAL", "SRC-MOE-REVISED", "SRC-CTEXT-CLASSICS")]
    schema = ROOT / "data" / "nomenclature" / "schema.md"
    manifest_path = ROOT / "data" / "nomenclature" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 2 or manifest.get("acceptance_profile") != "zh-external-screening-v2":
        raise ValueError("current manifest is not the expected v2 profile")
    research_schema_missing = [
        str((ROOT / rel).relative_to(ROOT))
        for rel in ("data/research/schema.md", "docs/research/schema.md")
        if not (ROOT / rel).exists()
    ]
    table_headers = {
        "nomenclature/items.tsv": read_tsv(ROOT / "data" / "nomenclature" / "items.tsv")[0],
        "nomenclature/chinese-origins.tsv": read_tsv(formal_origin_path)[0],
        "research/sources.tsv": source_header,
        "research/claims.tsv": read_tsv(ROOT / "data" / "research" / "claims.tsv")[0],
        "governance/task-receipts.tsv": read_tsv(ROOT / "data" / "governance" / "task-receipts.tsv")[0],
    }
    c1_kept_by_group = {g: sum(review1[i]["disposition"] == "retain-limited" for i in groups[g]) for g in ("R03", "R06", "R09")}
    c1_drop_by_group = {g: len(groups[g]) - c1_kept_by_group[g] for g in ("R03", "R06", "R09")}
    batch_chains = [
        {
            "batch_id": "middle-positive-three232",
            "producer": {"task_id": "01a10261-31d0-70c3-805f-77bd22f6572b", "path": str(P.relative_to(ROOT)).replace("\\", "/"), "sha256": LOCKS[P]},
            "counter_reviewer": {"task_id": "01a102e1-3569-7ee2-8143-47ad2375caef", "path": str(C1.relative_to(ROOT)).replace("\\", "/"), "sha256": LOCKS[C1]},
            "adjudicator": {"task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85", "path": str(A1.relative_to(ROOT)).replace("\\", "/"), "sha256": LOCKS[A1]},
        },
        {
            "batch_id": "middle-r02-r04-97",
            "producer": {"task_id": "01a10261-31d0-70c3-805f-77bd22f6572b", "path": str(P.relative_to(ROOT)).replace("\\", "/"), "sha256": LOCKS[P]},
            "counter_reviewer": {"task_id": "01a102c7-f455-7971-8e89-73c0b0ffaf72", "path": str(C2.relative_to(ROOT)).replace("\\", "/"), "sha256": LOCKS[C2]},
            "adjudicator": {"task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85", "path": str(A2.relative_to(ROOT)).replace("\\", "/"), "sha256": LOCKS[A2]},
        },
    ]
    inherited = {
        "chain": "realm-culture-five; only R09 S11/S12 qualification and limits are inherited",
        "producer_task_id": "01a101b8-681a-7922-87a4-d658a9d2774e",
        "producer_sha256": "6FA43A844B108C8F191A465EA14F62D5090B190348F3A3696774DE34A8006FA2",
        "counter_reviewer_task_id": "01a1023c-0569-7b00-957e-122b56a8e501",
        "counter_reviewer_sha256": "CB897B8C5F03D2A12D02DD1556E19B80FE1D15067EC29529BDD369C0441EBF37",
        "adjudicator_task_id": "01a1024e-cf81-7001-98ec-877d15d5e395",
        "adjudicator_sha256": "63F27E6BACFD4DDB349919FF61F87BA0A99B861360706288DA42D1CFCF353A03",
        "original_access_date": "2026-10-03",
        "scope_limit": "Older claims do not automatically approve current-member applicability.",
    }
    ext_count = len(claims) - len(inputs)
    summary = {
        "inputs_total": len(inputs), "unique_input_ids": len(set(i["input_id"] for i in inputs)),
        "batch_intersection": sorted(set(ids1) & set(ids2)),
        "batch_1": {"batch_id": "middle-positive-three232", "members": 232, "limited": len(adopt1), "withdrawn_candidate_links": len(drop1), "by_group_retained": c1_kept_by_group, "by_group_withdrawn": c1_drop_by_group},
        "batch_2": {"batch_id": "middle-r02-r04-97", "members": 97, "R02_limited": 26, "R04_limited": 12, "R04_withdrawn": 59, "R04_causality_members": ["NOM-001239", "NOM-001256", "NOM-001261"], "special_followups": ["NOM-001164", "NOM-001614", "NOM-001734", "NOM-001962"]},
        "claim_proposals": {"local": len(inputs), "external": ext_count, "total": len(claims), "all_status_proposed_receipt_blank": True},
        "negative_review": {
            "batch_1": "All 232 source proposals were reviewed; 105 rejected links are not negative-source checks.",
            "batch_2": {"actual_negative_spot_check_count": 0, "checked_ids": [], "source": "C2 explicit statement."},
            "no_upstream_after_search_claims": 0,
        },
        "existing_target_claim_observation": {
            "formal_rows": len(formal_targets), "formal_statuses": dict(formal_status), "formal_sources": dict(formal_sources),
            "staging_rows": len(staged_targets), "staging_statuses": dict(staged_status), "staging_sources": dict(staged_sources),
            "old_supported_statuses_carried": 0, "explicit_old_candidate_claims_for_supersession": ["ZHOR-003879"],
        },
    }
    projection = {
        "artifact_type": "mechanical-adjudicated-middle-two-batches-projection",
        "acceptance_state": "unaccepted-projection; not a formal table, receipt, N1 package, PROJECT control, or M2 acceptance",
        "date": "2026-10-04",
        "precedence": "A explicit correction > C complete member tables > non-conflicting P context",
        "scope": {
            "batches": ["middle-positive-three232", "middle-r02-r04-97"],
            "other_batches_included": False,
            "overlap_ids": [],
            "cross_batch_dependency": ["NOM-001062, dependency for historical NOM-001240 only; its row is excluded."],
        },
        "locks": {
            "batches": batch_chains, "inherited_realm_culture_five": inherited,
            "producer_input_sha256": LOCKS[P],
            "current_critical": {"path": "build/zh-critical.txt", "sha256": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00"},
            "paragraph_manifest": {"path": "build/manifests/paragraphs.jsonl", "sha256": "86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB"},
        },
        "schema_and_headers": {
            "nomenclature_schema": {"path": "data/nomenclature/schema.md", "sha256": digest(schema), "schema_version": 2, "profile": manifest["acceptance_profile"]},
            "manifest": {"path": "data/nomenclature/manifest.json", "sha256": digest(manifest_path), "schema_version": manifest["schema_version"], "acceptance_profile": manifest["acceptance_profile"], "chinese_research_complete": manifest["chinese_research_complete"]},
            "research_schema_document": {"found": False, "missing_paths": research_schema_missing, "fallback": "record actual sources.tsv and claims.tsv headers; use source constraints in data/nomenclature/schema.md"},
            "table_headers": table_headers,
            "table_hashes": {
                "data/research/sources.tsv": digest(ROOT / "data" / "research" / "sources.tsv"),
                "data/research/claims.tsv": digest(ROOT / "data" / "research" / "claims.tsv"),
                "data/nomenclature/items.tsv": digest(ROOT / "data" / "nomenclature" / "items.tsv"),
                "data/nomenclature/chinese-origins.tsv": digest(formal_origin_path),
                "build/staging/m2-repair-20260828-candidate/nomenclature/chinese-origins.tsv": digest(staged_origin_path),
            },
        },
        "source_registry_projection": {
            "existing_rows_read_only": [sources[x] for x in ("SRC-LOCAL-CRITICAL", "SRC-MOE-REVISED", "SRC-CTEXT-CLASSICS")],
            "local_source": local_source,
            "source_evidence": list(source_evidence.values()),
            "candidate_key_catalog": candidate_key_catalog,
            "screening_key_catalog": screening_key_catalog,
            "non_adopted_source_attempts": [{
                "source_key": "CTEXT-HONGFAN-ORIGINAL-FAILED",
                "source_id": "SRC-CTEXT-CLASSICS",
                "existing_registry_row": sources["SRC-CTEXT-CLASSICS"],
                "url": "https://ctext.org/shang-shu/great-plan/zhs",
                "version": "original registered CTEXT endpoint; no accessible content version captured in this pass",
                "accessed_at": "2026-10-04",
                "qualification": "registry classifies the Chinese classics database as primary-source; this attempt returned HTTP 403, so it supplies no adopted evidence in this projection.",
                "outcome": "not-used-after-403; no claim row cites this failed attempt",
            }],
            "unnumbered_source_keys": [k for k, v in source_evidence.items() if v["source_id"] is None],
            "rule": "No existing source row is modified; fixed Hongfan transcription remains unnumbered until main-task controlled registration.",
        },
        "historical_claim_references": source_refs,
        "explicit_old_claim_withdrawals": [{
            "claim_id": "ZHOR-003879", "item_id": "NOM-002024",
            "witness_path": "build/staging/m2-repair-20260828-candidate/nomenclature/chinese-origins.tsv",
            "witness_status": "supported", "source_id": "SRC-LOCAL-CRITICAL",
            "old_locator": "SU-000878-P0001",
            "reason": "A1 replaces the imprecise local assertion using 878P1—4 for the method distinction and 940P10 for dissolved Yuan-shen with retained consciousness.",
            "operation": "formal writer may lifecycle-supersede this candidate row; no source table is edited here.",
        }],
        "legacy_claim_observation": summary["existing_target_claim_observation"],
        "batch_summary": summary,
        "inputs": inputs,
        "proposed_chinese_origin_rows": claims,
        "assigned_ids": {"new_SRC": [], "new_NOM": [], "new_ZHOR": [], "N1_package_id": None},
        "signature_or_receipt": None,
        "negative_pool_checks": {
            "middle-positive-three232": {"negative_pool_spot_checks": None, "note": "232 proposed positive associations were fully reviewed; the 105 withdrawals do not claim no source exists."},
            "middle-r02-r04-97": {"actual_negative_spot_check_count": 0, "checked_input_ids": [], "note": "59 rejected broad links do not claim no source exists."},
        },
        "mechanical_checks": {
            "329_locked_C_members_exact": True, "distinct_members": True,
            "no_dangling_source_keys": True, "all_claim_rows_proposed_and_receipt_empty": True,
            "old_supported_or_ledger_accepted_reactivated": False,
            "kind_owner_first_anchor_or_name_structure_changed": False,
            "reserved_NOM_003338_to_003340_used": False,
            "reserved_ZHOR_007199_to_007207_used": False,
        },
    }
    jpath = JOB / "projection.json"
    mpath = JOB / "projection.md"
    jpath.write_text(json.dumps(projection, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    jhash = digest(jpath)
    md = f"""# 中段两批裁定结果机械投影

日期：2026-10-04。状态：**未接受的机械投影**；不是正式表、收据、N1 package、PROJECT控制或M2接受。仅供主任务按m2-repair-assemble路径受控写入。

## 范围与审裁链

- 输入为middle-positive-three232共232项及middle-r02-r04共97项；交集0，合计329个唯一ID，没有扩到其他中段批。
- 共用P为01a10261-31d0-70c3-805f-77bd22f6572b，锁{LOCKS[P]}。
- 232链：C 01a102e1-3569-7ee2-8143-47ad2375caef，锁{LOCKS[C1]}；A 01a0b8cd-4168-7bb2-a7fd-afa33b150d85，锁{LOCKS[A1]}。127项限域保留，105项撤本轮共享挂接。
- 97链：C 01a102c7-f455-7971-8e89-73c0b0ffaf72，锁{LOCKS[C2]}；A 01a0b8cd-4168-7bb2-a7fd-afa33b150d85，锁{LOCKS[A2]}。R02五行26项限用；R04本源／因果71项中12项限用、59项撤泛挂。每条链的P/C/A均为三个不同真实task_id。
- R09的X/M仅继承realm-culture-five已裁资格和原访问日2026-10-03；旧链不自动批准这些新成员。

## 投影规则与边界

- 每个输入保留P的词形、kind、登记锚及本书用法，并附C的适用义和限制；A局部修正优先于C，再优先于P中不冲突的用法。
- 建议claim逐成员窄化。每条均为proposed、claim_id未分配、evidence_receipt_id为空；既有supported或旧ledger状态没有自动复活。
- R04因果分义只挂001239、001256、001261。001164、001614、001734、001962继续连接天人五衰、呼风唤雨、轮回、阴阳各自接口；本批不报这些背景完成。
- 001240按历史短称消费，保留批外依赖NOM-001062；不得恢复其active状态。名称、kind、owner、首锚、名字结构均未改。
- 002024采用878P1—4及940P10修正；638P53仅辅助。唯一明确列出的候选旧claim撤用为ZHOR-003879。撤掉筛选关联不等于证明不存在其他外源。

## 来源与负向范围

- 现有SRC-MOE-REVISED、SRC-LOCAL-CRITICAL和SRC-CTEXT-CLASSICS行只读。每个词条的URL、版本、访问日、资格和适用限制在JSON逐源保存。
- 洪范固定版为2026-09-27标示版本、oldid=10641192，访问日2026-10-04；它是未核书影的电子录文，不是校勘定本。作为未编号source-row建议，不分配SRC号。旧CTEXT入口403；ZHOR-003917里的“后世道书水神／属性辞书”不随本批继承。
- C2声明对原P负向池实际抽查0项。其59项为正向关联撤回，不是no-upstream-after-search。232批105项亦是撤回候选挂接，不声称穷尽搜索。

## 核计

- C集合逐项匹配：R03 94、R06 58、R09 80、R02 26、R04 71；交集0。
- source key均落到本JSON已有source row或未编号建议行，无悬空键；建议claim总数{len(claims)}，本地{len(inputs)}，外部{ext_count}。
- 独立research/schema.md文件未找到；已记录现行nomenclature schema v2、manifest和sources.tsv／claims.tsv实际表头。
- JSON SHA-256：{jhash}
"""
    mpath.write_text(md, encoding="utf-8", newline="\n")
    print(json.dumps({
        "projection": str(jpath), "sha256": jhash, "report": str(mpath),
        "inputs": len(inputs), "claim_rows": len(claims), "external_claim_rows": ext_count,
        "groups": {g: len(v) for g, v in groups.items()},
        "retained_232": len(adopt1), "withdrawn_232": len(drop1),
        "retained_R02": sum(i in adopt2 for i in groups["R02"]),
        "retained_R04": sum(i in adopt2 for i in groups["R04"]),
        "withdrawn_R04": sum(i in drop2 for i in groups["R04"]),
        "legacy_target_claim_rows": {"formal": len(formal_targets), "staging": len(staged_targets)},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
