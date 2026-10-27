"""Build the F198 fragment from its locked graph and original P/C/A.

Run from any directory with: python -B generate_payload.py
No external research, formal writes, receipts, or current-task identity are
created here. All generated files stay inside this job.
"""
from __future__ import annotations

import csv
import copy
import hashlib
import importlib.util
import io
import json
import re
import shutil
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import unquote

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
GRAPH_PATH = ROOT / "data/nomenclature/discovery/r1-20261004-four-cultural.mechanical-draft.json"
GRAPH_SHA256 = "BE53592BB30930196CC6F097ECD683484485B057A2371384AB028876B6E1EE1D"
BATCHES = {"mythic-remaining64", "alchemy-body44", "geographic-remaining27", "artifacts-spells63"}
INPUTS = 198
NOM_INPUTS = 177
TP_INPUTS = 21
ZHOR_RANGE = (16752, 18251)
PIPELINE_SHA256 = "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294"
ITEMS_PATH = ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature/items.tsv"
FORMS_PATH = ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature/forms.tsv"
TP_PATH = ROOT / "build/translation-preparation/tp4-v2/materials-v2.json"
CRITICAL_PATH = ROOT / "build/zh-critical.txt"
EXISTING_SOURCES_PATH = ROOT / "data/research/sources.tsv"
MANIFEST_PATHS = (
    ROOT / "build/manifests/paragraphs.jsonl",
    ROOT / "build/manifests/paratext.jsonl",
    ROOT / "build/manifests/source-units.jsonl",
    ROOT / "build/manifests/volumes.jsonl",
)

# A explicitly retracts the old Fengshen 43 source for NOM-003100. The adopted
# interface is the locked late-cultivation source pair: MOE plus DaoInfo.
EFFECTIVE_SOURCE_IDS = {
    ("geographic-remaining", "EXT-13"): ["SRC-DAOINFO-DB", "SRC-MOE-REVISED"],
}

# The CBETA record is a Chinese Buddhist scripture translation. Its concrete
# carrier is a scripture edition, not a critical edition. The PDF carrier was
# inspected only as a rejected alternative and is not the adopted locator.
SOURCE_URL_OVERRIDES = {
    ("artifacts-spells", "S28", "SRC-CBETA-CANON"): [
        "https://raw.githubusercontent.com/cbeta-org/xml-p5/master/T/T14/T14n0475.xml",
    ],
}
SOURCE_FACT_OVERRIDES = {
    ("geographic-remaining", "EXT-13", "SRC-MOE-REVISED"):
        "教育部“鍊氣士”编者释义及相邻“吐纳”词义按2026-10-03已裁链继承；其有限用途是称人、炼养语域和方法辨别，不把3100定义成吐纳者或内丹阶位，也不把元气等同普通呼吸。",
    ("geographic-remaining", "EXT-13", "SRC-DAOINFO-DB"):
        "道教文化中心“炼气”背景按2026-10-03已裁链继承，仅供炼养语域；不据此把昆仑练气士扩成现实古代组织、统一教派或小说阶位。",
}

# New sources without a reusable registry row are classified from the locked
# P/C/A description of the actual carrier, not from hostname.
MANUAL_SOURCE_CONTRACTS = {
    ("alchemy-body", "R03"): ("primary-source", "classical-text", "primary", "冒襄《影梅庵忆语》卷一；维基文库数字转录", "C读到观演段；无底本影像、校勘或最早用例担保。"),
    ("alchemy-body", "R05"): ("authoritative-reference", "journal-article", "scholarly", "林富士；中央研究院历史语言研究所（作者机构；原刊书目见C）", "只读中文摘要及元数据；不声称读全文或已核同行评议。"),
    ("alchemy-body", "R07"): ("authoritative-reference", "journal-article", "scholarly", "《科学文化评论》8卷3期（2011）", "中文论文；PDF第8页为印刷60页、第9页为印刷61页；未另读赵避尘原书，不声称同行评议。"),
    ("alchemy-body", "R09"): ("authoritative-reference", "institutional-reference", "scholarly", "邓韵娜；正文署来源《中国网络文学研究》", "2026年类型研究／评论，只支持所锁C/A限定的现代类型观察；不证明《仙逆》直接承袭，不声称同行评议。"),
    ("alchemy-body", "R10C"): ("primary-source", "classical-text", "primary", "《西游真诠》第一回评语；维基文库数字转录", "后出评注活动页可读；固定oldid未成功直访。只证该评注的一种解释，不证《西游记》正文原义、最早词源或本书直借。"),
    ("alchemy-body", "R19"): ("primary-source", "classical-text", "primary", "陈玄祐《离魂记》；维基文库数字转录", "活动页读到篇文，页脚标oldid2608847；固定地址本次失败。不称亲核影印或独立传本。"),
    ("artifacts-spells", "S24"): ("primary-source", "classical-text", "primary", "《太平广记》卷012〈壶公〉固定版转录；维基文库", "固定版正文实读；类书转录，不称直读独立《神仙传》古本；原字“壶”不改作葫芦。"),
    ("artifacts-spells", "S25"): ("primary-source", "classical-text", "primary", "葛洪《抱朴子内篇》卷十七〈登涉〉；识典古籍中文转录", "实读中文原文段；仅据电子转录，不保证刊刻底本，不采用页面译文。"),
    ("artifacts-spells", "S26"): ("primary-source", "classical-text", "primary", "《西游记》第三十九回固定版转录；维基文库", "实读所锁中文小说段与固定版；只作类型词例，不证《仙逆》直接取用。"),
    ("geographic-remaining", "EXT-04"): ("authoritative-reference", "institutional-reference", "institutional", "广州市政府网站（转载《广州日报》文化介绍）", "2026-10-04直读；页面刊日2024-07-24。政府转载不记作独立学术考证；“浮山嫁罗山”不采为史实。"),
    ("geographic-remaining", "EXT-05"): ("authoritative-reference", "institutional-reference", "institutional", "武夷山国家公园福建管理局", "地方官方文化旅游介绍；正文经检索及HTTP取得并按C读界消费，不采用养生宣传、精确洞天名次或整套宗派起源说。"),
    ("geographic-remaining", "EXT-07"): ("primary-source", "classical-text", "primary", "《山海经》选段网络转录；古文岛现站同号页", "仅据所呈选段核字面；网页标题不是古篇名，不声称通读或校勘《海内西经》，站载朝代标签不作独立断代。"),
    ("geographic-remaining", "EXT-08"): ("authoritative-reference", "dictionary", "institutional", "汉典所载《国语辞典》释义段（C检索返回）", "直访后续失败／HTTP 403；C检索返回释义和辞典段。记录检索返回范围，不称直接读完整网页或采用其网络解释。"),
    ("mythic-remaining", "C24a"): ("authoritative-reference", "dictionary", "scholarly", "丁福保《佛学大辞典》数字转录；维基文库", "历史宗教辞书转录，不等于亲核其所引经疏或各宗解释；只用C24a/b锁定的短称、全称词界桥。"),
    ("mythic-remaining", "C25"): ("authoritative-reference", "institutional-reference", "institutional", "故宫博物院署名文物说明", "仅用现代中文机构材料中的“毗卢佛”短形；机构刊载不证明同行评议，不由此考定全略关系或清宫制度。"),
    ("mythic-remaining", "R02"): ("primary-source", "classical-text", "primary", "《国语·楚语下·观射父论绝地天通》中文电子转录；墨书院", "仅据“原文”所载九黎称名；网页编辑注释中的蚩尤及民族史不采用。"),
    ("mythic-remaining", "R03"): ("primary-source", "classical-text", "primary", "《搜神记》四库本卷十三数字转录；维基文库", "实读河神巨灵分山通河段；不认证最早来源或现实神迹。"),
    ("mythic-remaining", "R08"): ("authoritative-reference", "dictionary", "institutional", "台湾教育部《国语辞典简编本》〈生肖〉", "本C新读完整十二动物与地支配对；保“未羊”与小说“末羊”差异，不以辞书校小说字。"),
    ("mythic-remaining", "R10"): ("primary-source", "classical-text", "primary", "《千字文》篇首固定页转录；维基文库", "只取天地玄黄字序比照；页注“一作元”不改小说字形，不推出阴地分类、成因或优劣。"),
    ("mythic-remaining", "SP-S22"): ("primary-source", "classical-text", "primary", "《千字文》篇首固定页转录；维基文库", "继承前批C已读的oldid5752664；本C未重访。仅比照字序，不推出阴地分类、成因或优劣。"),
}

# These are narrow subject-lineage readings recorded by C/A. The conservative
# default is institutional documentation; names, stars and shared characters do
# not acquire an ancient lineage merely because a source uses similar wording.
LINEAGE_OVERRIDES = {
    ("alchemy-body", "R01"): "folk",  # Qixi festival term; not the spell mechanism.
    ("alchemy-body", "R03"): "classical",
    ("alchemy-body", "R05"): "daoist-religious",
    ("alchemy-body", "R07"): "alchemy",
    ("alchemy-body", "R09"): "modern",
    ("alchemy-body", "R10C"): "classical",
    ("alchemy-body", "R19"): "classical",
    ("artifacts-spells", "F符"): "daoist-religious",
    ("artifacts-spells", "S11"): "daoist-religious",
    ("artifacts-spells", "S14"): "folk",
    ("artifacts-spells", "S15"): "folk",
    ("artifacts-spells", "S19"): "alchemy",
    ("artifacts-spells", "S24"): "classical",
    ("artifacts-spells", "S25"): "daoist-religious",
    ("artifacts-spells", "S26"): "classical",
    ("artifacts-spells", "S27"): "classical",
    ("artifacts-spells", "S28"): "chinese-buddhist",
    ("geographic-remaining", "EXT-01"): "daoist-religious",
    ("geographic-remaining", "EXT-04"): "daoist-religious",
    ("geographic-remaining", "EXT-05"): "daoist-religious",
    ("geographic-remaining", "EXT-07"): "classical",
    ("mythic-remaining", "C24a"): "chinese-buddhist",
    ("mythic-remaining", "C25"): "chinese-buddhist",
    ("mythic-remaining", "R02"): "classical",
    ("mythic-remaining", "R03"): "classical",
    ("mythic-remaining", "R08"): "astronomy-calendar",
    ("mythic-remaining", "R10"): "classical",
    ("mythic-remaining", "R13"): "folk",
    ("mythic-remaining", "R14"): "chinese-buddhist",
    ("mythic-remaining", "R15"): "chinese-buddhist",
    ("mythic-remaining", "R16"): "chinese-buddhist",
    ("mythic-remaining", "R20"): "folk",
    ("mythic-remaining", "SP-S22"): "classical",
}
CLAIM_TYPE_OVERRIDES = {
    ("alchemy-body", "R03"): "historical-sense",
    ("alchemy-body", "R05"): "historical-sense",
    ("alchemy-body", "R07"): "historical-sense",
    ("alchemy-body", "R09"): "established-sense",
    ("alchemy-body", "R10C"): "historical-sense",
    ("alchemy-body", "R19"): "historical-sense",
    ("artifacts-spells", "S24"): "historical-sense",
    ("artifacts-spells", "S25"): "historical-sense",
    ("artifacts-spells", "S26"): "historical-sense",
    ("artifacts-spells", "S27"): "historical-sense",
    ("artifacts-spells", "S28"): "historical-sense",
    ("geographic-remaining", "EXT-07"): "historical-sense",
    ("mythic-remaining", "C24a"): "form",
    ("mythic-remaining", "C25"): "form",
    ("mythic-remaining", "R02"): "historical-sense",
    ("mythic-remaining", "R03"): "historical-sense",
    ("mythic-remaining", "R10"): "historical-sense",
    ("mythic-remaining", "SP-S22"): "historical-sense",
}

SOURCE_DATE_OVERRIDES = {
    # The C row itself says the 2025-10-09 XML header is neither visit date nor
    # ancient date. C read the XML during its 2026-10-04 batch.
    ("artifacts-spells", "S28"): ("2026-10-04", "C batch date; XML header timestamp 2025-10-09 is not access date."),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value) -> None:
    path = path.resolve()
    if not path.is_relative_to(JOB):
        raise ValueError(f"refusing output outside job: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def scoped_inputs(graph: dict) -> list[dict]:
    rows = [row for row in graph["inputs"] if row["batch"] in BATCHES]
    rows.sort(key=lambda row: row["input_id"])
    assert len(rows) == INPUTS, len(rows)
    assert sum(row["input_id"].startswith("NOM-") for row in rows) == NOM_INPUTS
    assert sum(row["input_id"].startswith("TP-") for row in rows) == TP_INPUTS
    return rows


def clean_cell(value: Any) -> str:
    if value is None:
        return ""
    return str(value).replace("\r", " ").replace("\n", " ").replace("\t", " ").strip()


def write_json(path: Path, value: Any) -> None:
    path = path.resolve()
    if not path.is_relative_to(JOB):
        raise ValueError(f"refusing output outside job: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def write_tsv(path: Path, header: list[str] | tuple[str, ...], rows: list[dict[str, str]]) -> None:
    if not path.resolve().is_relative_to(JOB):
        raise ValueError(f"refusing output outside job: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(header), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames is None:
            raise RuntimeError(f"missing TSV header: {path}")
        return list(reader.fieldnames), list(reader)


def ref_for(path: Path) -> dict[str, str]:
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path)}


def artifact_only(ref: dict[str, str]) -> dict[str, str]:
    return {"path": ref["path"], "sha256": ref["sha256"]}


def norm_batch(batch: str) -> str:
    return re.sub(r"[0-9]+$", "", batch)


def token_pattern(token: str) -> re.Pattern[str]:
    return re.compile(r"(?<![A-Za-z0-9_-])" + re.escape(token) + r"(?![A-Za-z0-9_-])")


def add_anchor_manifest(path: Path, anchors: dict[str, str]) -> None:
    with path.open("r", encoding="utf-8") as stream:
        for raw in stream:
            row = json.loads(raw)
            if "paragraph_id" in row and "zh_critical" in row:
                anchors[row["paragraph_id"]] = row["zh_critical"]
            if "source_unit_id" in row and "heading_critical" in row:
                anchors[f"{row['source_unit_id']}#heading"] = row["heading_critical"]
            if "volume_id" in row and "heading_critical" in row:
                anchors[f"{row['volume_id']}#heading"] = row["heading_critical"]


def lock_scope(text: str, token: str, artifact_ref: dict[str, str]) -> dict[str, Any]:
    lines = text.splitlines(keepends=True)
    pat = token_pattern(token)
    matches = [i for i, line in enumerate(lines) if line.startswith("|") and pat.search(line)]
    if not matches:
        raise RuntimeError(f"no exact locked C member row for {token}")
    # The first occurrence is the main per-member review table. TP rows in the
    # alchemy C have a later supplemental TP table; the main table is the scope.
    index = matches[0]
    return {
        "artifact": artifact_only(artifact_ref),
        "start_line": index + 1,
        "end_line": index + 1,
        "sha256": hashlib.sha256(lines[index].encode("utf-8")).hexdigest().upper(),
    }


def a_rule_member_ids(rule: str) -> set[str]:
    found: set[str] = set()
    pattern = re.compile(r"NOM-([0-9]{6}(?:/[0-9]{1,6})*)")
    for match in pattern.finditer(rule):
        parts = match.group(1).split("/")
        found.add("NOM-" + parts[0])
        for part in parts[1:]:
            full = part if len(part) == 6 else parts[0][:6 - len(part)] + part
            found.add("NOM-" + full)
    found.update(re.findall(r"TP-[0-9]{3}", rule))
    return found


def source_markdown_urls(text: str) -> list[str]:
    urls: list[str] = []
    for match in re.finditer(r"\]\((https?://[^)]+)\)", text):
        url = match.group(1).strip()
        if url not in urls:
            urls.append(url)
    return urls


def source_access_date(source: dict[str, Any], catalog: dict[tuple[str, str], dict[str, Any]], seen=()) -> tuple[str, str]:
    key = (source["batch"], source["source_key"])
    if key in SOURCE_DATE_OVERRIDES:
        return SOURCE_DATE_OVERRIDES[key]
    if key in seen:
        raise RuntimeError(f"source access-date inheritance loop: {key}")
    notes = list(source.get("source_access_dates", []))
    if not notes and source.get("locked_chain_review_note"):
        notes = [source["locked_chain_review_note"]]
    joined = "；".join(str(value) for value in notes)
    if "same-as-M" in joined:
        parent = catalog.get((source["batch"], "M"))
        if parent is None:
            raise RuntimeError(f"same-as-M has no M source record: {key}")
        date, parent_note = source_access_date(parent, catalog, (*seen, key))
        return date, f"{joined}；沿同批M的原访问日：{parent_note}"
    if "原访问" in joined:
        segment = joined.split("原访问", 1)[1]
        match = re.search(r"20[0-9]{2}-[0-9]{2}-[0-9]{2}", segment)
        if match:
            return match.group(), joined
    match = re.search(r"20[0-9]{2}-[0-9]{2}-[0-9]{2}", joined)
    if match:
        return match.group(), joined
    raise RuntimeError(f"no dated source access evidence for {key}: {joined}")


def source_fact_text(source: dict[str, Any], source_id: str) -> str:
    key = (source["batch"], source["source_key"], source_id)
    if key in SOURCE_FACT_OVERRIDES:
        return SOURCE_FACT_OVERRIDES[key]
    record = clean_cell(source.get("carrier_qualification", ""))
    raw_record = clean_cell(source.get("source_record_text", ""))
    if not record:
        record = raw_record
    elif raw_record and raw_record not in record and record not in raw_record:
        record = record + "；原锁来源记录=" + raw_record
    if not record:
        raise RuntimeError(f"positive source has no actual locked source fact: {key}")
    return record


def source_lineage(batch: str, key: str) -> str:
    return LINEAGE_OVERRIDES.get((batch, key), "institutional")


def source_claim_type(batch: str, key: str) -> str:
    return CLAIM_TYPE_OVERRIDES.get((batch, key), "established-sense")


def source_units_for_key(
    batch: str,
    key: str,
    role_rows: list[dict[str, Any]],
) -> list[str]:
    override = EFFECTIVE_SOURCE_IDS.get((batch, key))
    if override is not None:
        return list(override)
    id_sets = {tuple(sorted(row["reusable_source_ids"])) for row in role_rows}
    if len(id_sets) != 1:
        raise RuntimeError(f"one source key has inconsistent locked source IDs: {batch}/{key}/{id_sets}")
    ids = list(next(iter(id_sets)))
    return ids if ids else ["__C_SOURCE__"]


def source_urls_for_unit(
    batch: str,
    key: str,
    unit: str,
    source: dict[str, Any],
    locked_c_text: str,
) -> list[str]:
    override_key = (batch, key, unit)
    if override_key in SOURCE_URL_OVERRIDES:
        return list(SOURCE_URL_OVERRIDES[override_key])
    entries = source.get("sources", [])
    catalog_urls = [entry["url"] for entry in entries if entry.get("url")]
    declared_urls = [*source.get("actual_urls", []), *catalog_urls]
    c_urls = source_markdown_urls(locked_c_text)
    # Keep the locator byte-for-byte as it appears in locked C. Unicode and
    # percent-encoded URL paths may identify the same page while only the
    # former is present in the readable evidence.
    matched_c_urls = [
        url for url in c_urls
        if any(unquote(url) == unquote(declared) for declared in declared_urls)
    ]
    if matched_c_urls:
        return list(dict.fromkeys(matched_c_urls))
    if unit != "__C_SOURCE__":
        urls = [entry["url"] for entry in entries if entry.get("source_id") == unit and entry.get("url")]
        # C's locked row is the authority for the exact current locator. Use its
        # linked URLs where possible and preserve source-key history in notes.
        c_urls = source_markdown_urls(source.get("carrier_qualification", ""))
        selected = [url for url in urls if url in c_urls]
        if selected:
            return list(dict.fromkeys(selected))
        if urls:
            return list(dict.fromkeys(urls))
    urls = source_markdown_urls(source.get("carrier_qualification", ""))
    if not urls:
        urls = source_markdown_urls(source.get("source_record_text", ""))
    if not urls:
        urls = [entry["url"] for entry in entries if entry.get("url")]
    # The C for R03 recorded the exact /卷13 page in its qualified row; the
    # side catalog's URL was truncated, so markdown-linked C evidence wins.
    if not urls:
        raise RuntimeError(f"positive source has no successful locator in its locked C row: {batch}/{key}/{unit}")
    return list(dict.fromkeys(urls))


def source_base_row(
    batch: str,
    key: str,
    unit: str,
    source: dict[str, Any],
    existing: dict[str, dict[str, str]],
    urls: list[str],
    source_id: str,
    fact: str,
    access_date: str,
    access_note: str,
) -> dict[str, str]:
    if unit == "__C_SOURCE__":
        contract = MANUAL_SOURCE_CONTRACTS.get((batch, key))
        if contract is None:
            raise RuntimeError(f"missing source-specific carrier classification: {batch}/{key}")
        tier, source_kind, authority, publisher, carrier_note = contract
        base = {
            "language": "zh",
            "title": "；".join(str(item.get("label", "")) for item in source.get("sources", []) if item.get("label")) or f"{key}锁定来源",
            "publisher_or_owner": publisher,
            "tier": tier,
            "source_kind": source_kind,
            "authority_level": authority,
        }
    else:
        if unit not in existing:
            raise RuntimeError(f"reused source ID is absent from the read-only official registry: {unit}")
        original = existing[unit]
        base = {field: original[field] for field in (
            "tier", "language", "source_kind", "authority_level", "title", "publisher_or_owner"
        )}
        carrier_note = "沿用官方sources.tsv中此source_id的登记资格；不从hostname推断来源类别。"
        if unit == "SRC-CBETA-CANON" and (batch, key) == ("artifacts-spells", "S28"):
            base.update(tier="primary-source", source_kind="scripture-edition", authority_level="primary")
            carrier_note = "本锁源是《维摩诘所说经》汉文译本的电子载体；按primary-source/scripture-edition登记，不沿用critical-edition标签。"
    source_labels = [str(item.get("label", "")) for item in source.get("sources", [])
                     if item.get("label") and (unit == "__C_SOURCE__" or item.get("source_id") == unit)]
    title_detail = "；".join(dict.fromkeys(source_labels)) or str(base["title"])
    title = clean_cell(f"F198/{batch}/{key}｜{title_detail}")
    note_parts = [
        f"F198 source_key={key}; source batch={batch}; underlying registry ID={unit if unit != '__C_SOURCE__' else 'no prior reusable ID'}.",
        carrier_note,
        "本批锁定C/A来源事实与资格=" + clean_cell(source.get("carrier_qualification", "")),
        "C来源行原文=" + clean_cell(source.get("source_record_text", "")),
        "本地解析locator=" + "；".join(urls),
        "原访问日记录=" + clean_cell(access_note),
    ]
    prior = source.get("prior_chain")
    if prior:
        prior_path = resolve_prior_chain(prior)
        note_parts.append(f"被继承来源审裁={prior_path.relative_to(ROOT).as_posix()}#{sha256(prior_path)}")
    return {
        "source_id": source_id,
        "tier": str(base["tier"]),
        "language": str(base["language"]),
        "source_kind": str(base["source_kind"]),
        "authority_level": str(base["authority_level"]),
        "title": title,
        "publisher_or_owner": clean_cell(base["publisher_or_owner"]),
        "locator": urls[0],
        "accessed_at": access_date,
        "allowed_use": clean_cell(fact),
        "notes": clean_cell("；".join(note_parts)),
    }


def resolve_prior_chain(value: str) -> Path:
    candidate = Path(value)
    if candidate.is_absolute():
        path = candidate
    elif value.startswith("data/"):
        path = ROOT / value
    else:
        path = ROOT / "data/nomenclature/discovery" / value
    if not path.is_file():
        raise RuntimeError(f"declared inherited source adjudication is missing: {value}")
    return path


def source_row_id(batch: str, key: str, unit: str, number: int) -> str:
    return f"SRC-M2-F198-{number:04d}"


def load_pipeline():
    sys.dont_write_bytecode = True
    if str(ROOT / "scripts") not in sys.path:
        sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("f198_locked_novel_pipeline", ROOT / "scripts/novel_pipeline.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load standard pipeline")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    if sha256(ROOT / "scripts/novel_pipeline.py") != PIPELINE_SHA256:
        raise RuntimeError("standard pipeline differs from the task's declared current hash")
    return module


def verify_graph_inputs(graph: dict[str, Any]) -> tuple[dict[str, str], list[dict[str, str]]]:
    if sha256(GRAPH_PATH) != GRAPH_SHA256:
        raise RuntimeError("locked four-cultural graph hash mismatch")
    hashes: dict[str, str] = {GRAPH_PATH.relative_to(ROOT).as_posix(): GRAPH_SHA256}
    # These three repository dependencies advanced after the locked graph was
    # produced. The task explicitly names the current pipeline and candidate;
    # schema and base items are recorded with both byte hashes below. P/C/A
    # artifacts and every other graph dependency must remain exact.
    known_current_drift = {
        "data/nomenclature/schema.md": (
            "46C402F0B2E15BAFE3C82E7E5D2AD600E956D3B47297CB46BD1041458D8C5273",
            "66285F31A15D89EF29B58ECF9555B90022CA97DE3DBAC02CA6B8E09A2AE06E1A",
        ),
        "scripts/novel_pipeline.py": (
            "3BFD0F4FB437AE15C6852B574D1AA9272B8EE33C4B2C8F17F7BA3E9D54859310",
            PIPELINE_SHA256,
        ),
        "data/nomenclature/items.tsv": (
            "72ACEAC00A61C131B08EDC2E6A11D80F6FB79BF9706DC5CEB0732B663CC3DB7F",
            "42689A5C62F8DA2498D024A8DE982BEDF8752585A2F8E8D0EA53B682834A918E",
        ),
    }
    drift: list[dict[str, str]] = []
    for relative, expected in graph["input_hashes_and_versions"].items():
        path = ROOT / relative
        actual = sha256(path)
        if actual != str(expected).upper():
            known = known_current_drift.get(relative)
            if not known or str(expected).upper() != known[0] or actual != known[1]:
                raise RuntimeError(f"graph-declared input hash mismatch outside recorded current drift: {relative} {expected} != {actual}")
            drift.append({"path": relative, "graph_sha256": known[0], "current_sha256": actual,
                          "disposition": "recorded-current-dependency-drift; graph and source artifacts remain unchanged"})
        hashes[relative] = actual
    for path, expected in (
        (ITEMS_PATH, "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF"),
        (FORMS_PATH, "4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04"),
        (ROOT / "scripts/novel_pipeline.py", PIPELINE_SHA256),
    ):
        actual = sha256(path)
        if actual != expected:
            raise RuntimeError(f"explicit current input hash mismatch: {path.relative_to(ROOT)}")
        hashes[path.relative_to(ROOT).as_posix()] = actual
    return hashes, drift


def load_chains(graph: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]], dict[str, str]]:
    chains: dict[str, dict[str, Any]] = {}
    docs: dict[str, dict[str, Any]] = {}
    excerpts: dict[str, str] = {}
    for chain in graph["batch_chains"]:
        batch = chain["batch"]
        refs = {role: chain[role] for role in ("P", "C", "A")}
        texts: dict[str, str] = {}
        task_ids = []
        for role, ref in refs.items():
            path = ROOT / ref["path"]
            if sha256(path) != ref["sha256"].upper():
                raise RuntimeError(f"locked {role} artifact hash mismatch: {ref['path']}")
            text = path.read_text(encoding="utf-8")
            texts[role] = text
            task_ids.append(ref["task_id"])
            docs[f"{batch}:{role}"] = {**ref, "text": text}
        if len(set(task_ids)) != 3:
            raise RuntimeError(f"P/C/A tasks are not three distinct real IDs: {batch}")
        p_ref, c_ref, a_ref = refs["P"], refs["C"], refs["A"]
        if p_ref["sha256"].upper() not in texts["C"].upper() or p_ref["task_id"] not in texts["C"]:
            raise RuntimeError(f"C does not bind the exact P output: {batch}")
        if c_ref["sha256"].upper() not in texts["A"].upper() or c_ref["task_id"] not in texts["A"]:
            raise RuntimeError(f"A does not bind the exact C output: {batch}")
        if any(task not in texts["A"] for task in task_ids):
            raise RuntimeError(f"A does not identify all three original task IDs: {batch}")
        lines = texts["A"].splitlines()
        if len(lines) < 20 or not lines[18].startswith("采用C"):
            raise RuntimeError(f"A has no expected explicit batch adoption sentence: {batch}")
        excerpts[batch] = lines[18]
        chains[batch] = {**chain, "refs": refs, "texts": texts}
    return chains, docs, excerpts


def original_source_chains(
    rows: list[dict[str, Any]],
    catalog: dict[tuple[str, str], dict[str, Any]],
    chains: dict[str, dict[str, Any]],
) -> tuple[dict[tuple[str, str], list[str]], dict[str, str]]:
    prior_by_key: dict[tuple[str, str], list[str]] = defaultdict(list)
    prior_hashes: dict[str, str] = {}
    positive_pairs = {(norm_batch(row["batch"]), r["source_key"])
                      for row in rows for r in row["source_key_roles"]
                      if r["role"] in {"limited-adopt", "inherited-limited"}}
    current_paths = {ref["path"] for chain in chains.values() for ref in chain["refs"].values()}
    for key in sorted(positive_pairs):
        source = catalog.get(key)
        if source is None:
            raise RuntimeError(f"positive source key is absent from catalog: {key}")
        prior = source.get("prior_chain")
        if not prior:
            continue
        path = resolve_prior_chain(prior)
        rel = path.relative_to(ROOT).as_posix()
        if rel not in current_paths:
            digest = sha256(path)
            prior_hashes[rel] = digest
            prior_by_key[key].append(rel)
        else:
            prior_by_key[key].append(rel)
    return prior_by_key, prior_hashes


def a_rules_for_input(row: dict[str, Any], chain: dict[str, Any]) -> list[str]:
    token = row["input_id"]
    matched = []
    for rule in chain["A_rules"]:
        if token in a_rule_member_ids(rule):
            matched.append(rule)
    return matched


def locked_prior_attachments(
    batch: str,
    roles: list[dict[str, Any]],
    prior_by_key: dict[tuple[str, str], list[str]],
    prior_hashes: dict[str, str],
    chain: dict[str, Any],
) -> list[dict[str, Any]]:
    current_paths = {chain["refs"][role]["path"] for role in ("P", "C", "A")}
    attachments: dict[tuple[str, str], dict[str, Any]] = {}
    for role in roles:
        for path in prior_by_key.get((batch, role["source_key"]), []):
            if path in current_paths:
                continue
            digest = prior_hashes.get(path, sha256(ROOT / path))
            parent_role = next((name for name in ("C", "P", "A")
                                if re.search(r"(?<![A-F0-9])" + digest + r"(?![A-F0-9])",
                                             chain["texts"][name].upper())), None)
            if parent_role is None:
                raise RuntimeError(f"prior source adjudication is not hash-locked by current P/C/A: {path}")
            identity = (path, digest)
            attachments[identity] = {
                "artifact": {"path": path, "sha256": digest},
                "locked_by": artifact_only(chain["refs"][parent_role]),
            }
            # A reused external-source adjudication often locks its original
            # P/C evidence in a receipt table. Carry those exact source-bearing
            # artifacts as children; this preserves the URL and qualification
            # chain without treating the old A as a stand-alone source citation.
            parent_ref = {"path": path, "sha256": digest}
            parent_text = (ROOT / path).read_text(encoding="utf-8")
            for line in parent_text.splitlines():
                if ".producer.md" not in line and ".counter-review.md" not in line:
                    continue
                doc_paths = re.findall(r"`((?:data|build)/[^`]+\.(?:producer|counter-review)\.md)`", line)
                digests = re.findall(r"`([A-F0-9]{64})`", line)
                if len(doc_paths) != 1 or len(digests) != 1:
                    continue
                child_path, child_digest = doc_paths[0], digests[0]
                if child_path in current_paths or (child_path, child_digest) in attachments:
                    continue
                if sha256(ROOT / child_path) != child_digest:
                    raise RuntimeError(f"prior source P/C lock drifted: {child_path}")
                attachments[(child_path, child_digest)] = {
                    "artifact": {"path": child_path, "sha256": child_digest},
                    "locked_by": parent_ref,
                }
    return list(attachments.values())


def main() -> None:
    graph = read_json(GRAPH_PATH)
    input_hashes, input_hash_drift = verify_graph_inputs(graph)
    rows = scoped_inputs(graph)
    chains, docs, excerpts = load_chains(graph)
    locked_c_text_by_batch = {norm_batch(batch): chain["texts"]["C"] for batch, chain in chains.items()}
    pipeline = load_pipeline()

    source_catalog = {}
    for source in graph["source_catalog"]:
        key = (source["batch"], source["source_key"])
        if key in source_catalog:
            raise RuntimeError(f"duplicate source catalog key: {key}")
        source_catalog[key] = source
    official_header, official_sources = read_tsv(EXISTING_SOURCES_PATH)
    if tuple(official_header) != tuple(pipeline.RESEARCH_SOURCE_HEADER):
        raise RuntimeError("official research sources header differs from the standard schema")
    existing_by_id = {source["source_id"]: source for source in official_sources}

    roles_by_pair: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    roles_by_input: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        batch = norm_batch(row["batch"])
        for role in row["source_key_roles"]:
            record = {**role, "input_id": row["input_id"], "batch": batch}
            roles_by_input[row["input_id"]].append(record)
            if role["role"] in {"limited-adopt", "inherited-limited"}:
                roles_by_pair[(batch, role["source_key"])].append(record)

    graph_claims: dict[tuple[str, str, str], dict[str, Any]] = {}
    for claim in graph["claims"]:
        if claim["scope"] != "external":
            continue
        key = (norm_batch(claim["projection_key"].split("/")[1]), claim["input_id"], claim["source_key"])
        if key in graph_claims:
            raise RuntimeError(f"duplicate external claim projection: {key}")
        graph_claims[key] = claim
    expected_claim_keys = {(batch, record["input_id"], record["source_key"])
                           for (batch, _), records in roles_by_pair.items() for record in records}
    if expected_claim_keys != set(graph_claims):
        raise RuntimeError(
            f"positive source-role coverage differs from proposed external claims; "
            f"missing={sorted(expected_claim_keys-set(graph_claims))[:8]} extra={sorted(set(graph_claims)-expected_claim_keys)[:8]}"
        )

    units_by_pair: dict[tuple[str, str], list[str]] = {}
    source_unit_keys: list[tuple[str, str, str]] = []
    for pair, role_rows in sorted(roles_by_pair.items()):
        units = source_units_for_key(pair[0], pair[1], role_rows)
        units_by_pair[pair] = units
        for unit in units:
            source_unit_keys.append((pair[0], pair[1], unit))
    source_unit_keys.sort()
    if not source_unit_keys:
        raise RuntimeError("F198 unexpectedly has no positively adopted source keys")
    source_id_by_unit = {
        unit_key: source_row_id(*unit_key, index)
        for index, unit_key in enumerate(source_unit_keys, start=1)
    }
    if len(set(source_id_by_unit.values())) != len(source_id_by_unit):
        raise RuntimeError("duplicate F198 source IDs")

    all_items_header, all_item_rows = read_tsv(ITEMS_PATH)
    if tuple(all_items_header) != tuple(pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]):
        raise RuntimeError("current items header differs from the standard schema")
    owners_all = {row["item_id"]: row for row in all_item_rows}
    forms_header, forms = read_tsv(FORMS_PATH)
    if tuple(forms_header) != tuple(pipeline.NOMENCLATURE_TABLE_SCHEMAS["forms"]):
        raise RuntimeError("current forms header differs from the standard schema")
    tp_doc = read_json(TP_PATH)
    tp_entries = tp_doc.get("entries")
    if not isinstance(tp_entries, list):
        raise RuntimeError("locked TP materials do not contain entries")
    tp_by_id = {entry["id"]: entry for entry in tp_entries}
    anchors: dict[str, str] = {}
    for path in MANIFEST_PATHS:
        add_anchor_manifest(path, anchors)
    current_critical_sha = sha256(CRITICAL_PATH)

    prior_by_key, prior_hashes = original_source_chains(rows, source_catalog, chains)
    source_rows_by_id: dict[str, dict[str, str]] = {}
    source_audit: list[dict[str, Any]] = []
    for unit_key in source_unit_keys:
        batch, key, unit = unit_key
        source = source_catalog[(batch, key)]
        urls = source_urls_for_unit(batch, key, unit, source, locked_c_text_by_batch[batch])
        fact = source_fact_text(source, unit)
        access_date, access_note = source_access_date(source, source_catalog)
        source_id = source_id_by_unit[unit_key]
        source_row = source_base_row(
            batch, key, unit, source, existing_by_id, urls, source_id, fact, access_date, access_note,
        )
        if source_row["tier"] not in pipeline.UPSTREAM_CHINESE_SOURCE_TIERS:
            raise RuntimeError(f"source tier is not an accepted Chinese upstream tier: {unit_key}/{source_row['tier']}")
        if source_row["source_kind"] not in pipeline.RESEARCH_SOURCE_KINDS:
            raise RuntimeError(f"source_kind outside standard schema: {unit_key}/{source_row['source_kind']}")
        if source_row["authority_level"] not in {"primary", "scholarly", "institutional"}:
            raise RuntimeError(f"source authority outside standard schema: {unit_key}/{source_row['authority_level']}")
        for cell in source_row.values():
            if "\t" in cell or "\n" in cell or "\r" in cell:
                raise RuntimeError(f"source row contains a control separator: {unit_key}")
        source_rows_by_id[source_id] = source_row
        source_audit.append({
            "source_key": key,
            "batch": batch,
            "underlying_source_id": unit,
            "assigned_source_id": source_id,
            "title": source_row["title"],
            "source_type": {"tier": source_row["tier"], "source_kind": source_row["source_kind"], "authority_level": source_row["authority_level"]},
            "source_access_date": access_date,
            "source_access_date_record": access_note,
            "selected_success_locators": urls,
            "locked_source_record": source.get("source_record_text", ""),
            "locked_carrier_qualification": source.get("carrier_qualification", ""),
            "external_member_count": len(roles_by_pair[(batch, key)]),
            "prior_chain_evidence": prior_by_key.get((batch, key), []),
            "claim_lineage_default_or_override": source_lineage(batch, key),
            "claim_type_default_or_override": source_claim_type(batch, key),
        })

    origins: list[dict[str, str]] = []
    tp_claims_by_input: dict[str, list[dict[str, str]]] = defaultdict(list)
    claim_ids_by_input: dict[str, list[str]] = defaultdict(list)
    source_ids_by_input: dict[str, set[str]] = defaultdict(set)
    origin_number = ZHOR_RANGE[0]
    for row in rows:
        input_id = row["input_id"]
        batch = norm_batch(row["batch"])
        for role in sorted(roles_by_input[input_id], key=lambda x: x["source_key"]):
            if role["role"] not in {"limited-adopt", "inherited-limited"}:
                continue
            key = role["source_key"]
            graph_claim = graph_claims[(batch, input_id, key)]
            graph_source = source_catalog[(batch, key)]
            expected_source_hash = hashlib.sha256(graph_source["source_record_text"].encode("utf-8")).hexdigest().upper()
            declared_source_hash = graph_claim.get("evidence", {}).get("source_record_sha256")
            if declared_source_hash and declared_source_hash.upper() != expected_source_hash:
                raise RuntimeError(f"source record hash drift for {input_id}/{key}")
            units = source_units_for_key(batch, key, [role])
            for unit in units:
                unit_key = (batch, key, unit)
                source_id = source_id_by_unit[unit_key]
                source_row = source_rows_by_id[source_id]
                urls = source_urls_for_unit(batch, key, unit, graph_source, locked_c_text_by_batch[batch])
                fact = source_fact_text(graph_source, unit)
                date, access_note = source_access_date(graph_source, source_catalog)
                lineage = source_lineage(batch, key)
                claim_type = source_claim_type(batch, key)
                if input_id.startswith("NOM-"):
                    if origin_number > ZHOR_RANGE[1]:
                        raise RuntimeError("ZHOR reservation exhausted")
                    claim_id = f"ZHOR-{origin_number:06d}"
                    origin_number += 1
                    c_row_scope = lock_scope(chains[row["batch"]]["texts"]["C"], input_id, chains[row["batch"]]["refs"]["C"])
                    c_lines = chains[row["batch"]]["texts"]["C"].splitlines()
                    c_member_row = c_lines[c_row_scope["start_line"] - 1]
                    a_rules = a_rules_for_input(row, chains[row["batch"]])
                    note_parts = [
                        f"F198 inherited cultural claim; input={input_id}; source_key={key}; source unit={unit}.",
                        "逐源事实与资格沿锁定C来源行；本条本次未重访外源。",
                        "C来源原文=" + clean_cell(graph_source.get("source_record_text", "")),
                        "C来源资格与限界=" + clean_cell(graph_source.get("carrier_qualification", "")),
                        "本输入C成员行=" + clean_cell(c_member_row),
                        "本输入A/C当地应用与披露限度=" + clean_cell(row["complete_local_use_and_limits"]),
                        "来源访问日记录=" + clean_cell(access_note),
                    ]
                    if a_rules:
                        note_parts.append("A明定差分索引=" + clean_cell("；".join(a_rules)))
                    if source_row["notes"]:
                        note_parts.append("来源资格登记说明见当前SRC-M2-F198行及其锁定C/A引用。")
                    origins.append({
                        "claim_id": claim_id,
                        "item_id": input_id,
                        "claim_type": claim_type,
                        "lineage": lineage,
                        "claim_text": clean_cell(fact),
                        "source_id": source_id,
                        "locator": clean_cell("；".join(urls)),
                        "evidence_excerpt_or_fact": clean_cell(graph_source["source_record_text"]),
                        "accessed_at": date,
                        "evidence_receipt_id": "",
                        "status": "supported",
                        "notes": clean_cell("；".join(note_parts)),
                    })
                    claim_ids_by_input[input_id].append(claim_id)
                else:
                    tp_claim = {
                        "claim_type": claim_type,
                        "lineage": lineage,
                        "claim_text": clean_cell(fact),
                        "source_id": source_id,
                        "locator": clean_cell("；".join(urls)),
                        "evidence_excerpt_or_fact": clean_cell(graph_source["source_record_text"]),
                        "accessed_at": date,
                        "notes": clean_cell(
                            f"F198 TP-only external_claim; {input_id}/{key}/{unit}. "
                            "沿锁定P/C/A的实有外源结论，不创建NOM。来源日期记录=" + access_note +
                            "；当地TP声源、条件、版本与限度=" + row["complete_local_use_and_limits"]
                        ),
                    }
                    tp_claims_by_input[input_id].append(tp_claim)
                source_ids_by_input[input_id].add(source_id)

    origins.sort(key=lambda claim: int(claim["claim_id"].split("-")[1]))
    source_rows = [source_rows_by_id[key] for key in sorted(source_rows_by_id)]
    if len(origins) != origin_number - ZHOR_RANGE[0]:
        raise RuntimeError("ZHOR allocation is not contiguous")
    if origins and int(origins[-1]["claim_id"].split("-")[1]) > ZHOR_RANGE[1]:
        raise RuntimeError("last ZHOR ID exceeds the reserved range")

    evidence_graph = ref_for(GRAPH_PATH)
    tp_ref = ref_for(TP_PATH)
    anchor_hashes: dict[str, str] = {}
    for row in rows:
        input_id = row["input_id"]
        batch = row["batch"]
        chain = chains[batch]
        c_scope = lock_scope(chain["texts"]["C"], input_id, chain["refs"]["C"])
        if input_id.startswith("NOM-"):
            if input_id not in owners_all:
                raise RuntimeError(f"NOM input absent from current candidate items: {input_id}")
            owner = owners_all[input_id]
            if owner["research_status"] == "deprecated":
                raise RuntimeError(f"current F198 NOM input is deprecated and needs an explicit exit: {input_id}")
            if owner["source_status"] == "source-question":
                raise RuntimeError(f"unresolved current source question blocks this input: {input_id}")
            anchor = owner["context_anchor"]
            item_ids = [input_id]
            input_key = f"item:{input_id}"
        else:
            if input_id not in tp_by_id:
                raise RuntimeError(f"TP input is absent from inherited TP materials: {input_id}")
            anchor = pipeline.m2_external_tp_anchor(tp_by_id[input_id])
            item_ids = []
            input_key = input_id
        if anchor not in anchors:
            raise RuntimeError(f"current D758 local anchor is absent from generated manifests: {input_id}/{anchor}")
        anchor_lock = {"anchor": anchor, "sha256": pipeline.sha256_text(anchors[anchor])}
        anchor_hashes[anchor] = anchor_lock["sha256"]
        if c_scope["artifact"] != artifact_only(chain["refs"]["C"]):
            raise RuntimeError("C scope reference differs from locked chain")
        if input_id not in chain["C_member_ids"]:
            raise RuntimeError(f"input not declared in C member scope: {input_id}")

    groups: list[dict[str, Any]] = []
    coverage: list[dict[str, Any]] = []
    for index, row in enumerate(rows, start=1):
        input_id = row["input_id"]
        batch = norm_batch(row["batch"])
        chain = chains[row["batch"]]
        c_ref = chain["refs"]["C"]
        c_scope = lock_scope(chain["texts"]["C"], input_id, c_ref)
        c_row = chain["texts"]["C"].splitlines()[c_scope["start_line"] - 1]
        local_use = clean_cell(row["complete_local_use_and_limits"])
        if not local_use:
            raise RuntimeError(f"input has no complete locked local interpretation/limits: {input_id}")
        if input_id.startswith("NOM-"):
            owner = owners_all[input_id]
            anchor = owner["context_anchor"]
            item_ids = [input_id]
            input_key = f"item:{input_id}"
        else:
            anchor = pipeline.m2_external_tp_anchor(tp_by_id[input_id])
            item_ids = []
            input_key = input_id
        anchor_lock = {"anchor": anchor, "sha256": pipeline.sha256_text(anchors[anchor])}
        a_rules = a_rules_for_input(row, chain)
        role_rows = roles_by_input[input_id]
        adopted_roles = [r for r in role_rows if r["role"] in {"limited-adopt", "inherited-limited"}]
        positive = bool(adopted_roles)
        claim_ids = sorted(claim_ids_by_input.get(input_id, []))
        external_claims = sorted(tp_claims_by_input.get(input_id, []), key=lambda claim: (claim["source_id"], claim["locator"]))
        expected_graph_claims = [graph_claims[(batch, input_id, r["source_key"])] for r in adopted_roles]
        if positive != bool(claim_ids or external_claims):
            raise RuntimeError(f"positive classification and emitted claims differ: {input_id}")
        if input_id.startswith("NOM-") and external_claims:
            raise RuntimeError(f"NOM input incorrectly received TP external_claims: {input_id}")
        if input_id.startswith("TP-") and claim_ids:
            raise RuntimeError(f"TP input incorrectly received a NOM/ ZHOR claim: {input_id}")
        source_ids = sorted(source_ids_by_input.get(input_id, set()))
        prior_attachments = locked_prior_attachments(batch, adopted_roles, prior_by_key, prior_hashes, chain) if positive else []
        input_evidence = [artifact_only(chain["refs"][role]) for role in ("P", "C", "A")]
        input_evidence.append(evidence_graph)
        if input_id.startswith("TP-"):
            input_evidence.append(tp_ref)
        input_evidence.extend(attachment["artifact"] for attachment in prior_attachments)
        for role in adopted_roles:
            input_evidence.extend(
                {"path": path, "sha256": prior_hashes.get(path, sha256(ROOT / path))}
                for path in prior_by_key.get((batch, role["source_key"]), [])
            )
        deduped_evidence = []
        seen_evidence = set()
        for ref in input_evidence:
            identity = (ref["path"], ref["sha256"])
            if identity not in seen_evidence:
                seen_evidence.add(identity)
                deduped_evidence.append(ref)
        category = row["final_disposition"]["category"]
        rationale_parts = [
            f"F198 input={input_id}; locked A/C disposition={category}.",
            "Original C member row is exact reviewed_scope; original P/C/A artifacts remain attached and unchanged.",
            "C source keys=" + ",".join(r["source_key"] for r in role_rows),
            "C source roles=" + ",".join(f"{r['source_key']}:{r['role']}" for r in role_rows),
        ]
        if a_rules:
            rationale_parts.append("A明确差分索引（按原A规则整理；规则原文锁于A）=" + "；".join(a_rules))
        if positive:
            rationale_parts.append("仅投影A/C明确采用的有限外源；每项source qualification与当地限制见所锁C行及来源行。")
        else:
            rationale_parts.append("撤挂、排误、比较、screening-only或不追加均不升级为positive external claim；不声称穷尽查无源。")
        group = {
            "group_id": f"M2-SCREEN-F198-{index:04d}",
            "input_ids": [input_key],
            "mode": "reuse" if positive else "no-additional-external",
            "item_ids": item_ids,
            "required_claim_ids": claim_ids,
            "rationale": clean_cell("；".join(rationale_parts)),
            "in_book_interpretation": clean_cell("锁定A/C当地解释与限制=" + local_use + "；C原成员行=" + c_row),
            "limits": clean_cell("只在所锁A/C成员行的语义、声源、条件与披露范围内使用=" + local_use),
            "evidence": deduped_evidence,
            "local_anchors": [anchor_lock],
            "destination": None,
            "later_translation_guidance": "只作为中文文化背景及当地义界输入M3；本片段不拟英文名或译名。",
        }
        if positive:
            if input_id.startswith("NOM-") and not claim_ids:
                raise RuntimeError(f"positive NOM input has no new origins rows: {input_id}")
            if input_id.startswith("TP-") and not external_claims:
                raise RuntimeError(f"positive TP input lost its locked external_claims: {input_id}")
            for original in expected_graph_claims:
                if "按C source" in original.get("claim_text", ""):
                    raise RuntimeError(f"unresolved source placeholder in graph member: {input_id}")
            inherited = {
                "schema_version": 2,
                "producer": {"task_id": chain["refs"]["P"]["task_id"], "artifact": artifact_only(chain["refs"]["P"])},
                "counter_review": {
                    "task_id": chain["refs"]["C"]["task_id"],
                    "artifact": artifact_only(chain["refs"]["C"]),
                    "locks_producer_sha256": chain["refs"]["P"]["sha256"],
                },
                "adjudication": {
                    "task_id": chain["refs"]["A"]["task_id"],
                    "artifact": artifact_only(chain["refs"]["A"]),
                    "locks_counter_review_sha256": chain["refs"]["C"]["sha256"],
                    "disposition": "adopted-with-limits",
                    "disposition_excerpt": excerpts[row["batch"]],
                },
                "members": [],
            }
            if prior_attachments:
                inherited["attachments"] = prior_attachments
            member = {
                "item_id": input_id if input_id.startswith("NOM-") else "",
                "claim_ids": claim_ids,
                "source_ids": source_ids,
                "name_analysis_ids": [],
                "local_anchors": [anchor_lock],
                "adjudication_excerpt": excerpts[row["batch"]],
                "projection_sha256": "",
                "input_ids": [input_key],
                "external_claims": external_claims,
                "reviewed_scope": c_scope,
            }
            inherited["members"].append(member)
            group["inherited_chain"] = inherited
            member["projection_sha256"] = pipeline.canonical_payload_sha256(
                pipeline._m2_external_inherited_member_projection(
                    group,
                    member,
                    tables={"chinese-origins": origins, "name-analysis": []},
                    source_metadata=source_rows_by_id,
                )
            )
        elif claim_ids or external_claims:
            raise RuntimeError(f"non-positive input unexpectedly has an external claim: {input_id}")
        groups.append(group)
        coverage.append({
            "input_id": input_id,
            "normalized_batch": batch,
            "A_disposition": row["final_disposition"],
            "source_key_roles": [{"source_key": r["source_key"], "role": r["role"], "reusable_source_ids": r["reusable_source_ids"]} for r in role_rows],
            "positive": positive,
            "C_member_row": c_row,
            "C_reviewed_scope": c_scope,
            "A_specific_rule_summaries": a_rules,
            "local_interpretation_and_limits": local_use,
            "local_anchor": anchor_lock,
            "claim_ids": claim_ids,
            "TP_external_claim_count": len(external_claims),
            "source_ids": source_ids,
            "PCA_evidence": deduped_evidence,
        })

    if len(groups) != INPUTS:
        raise RuntimeError(f"group count differs from scoped input count: {len(groups)}")
    if sum(bool(group.get("inherited_chain")) for group in groups) != sum(bool(roles_by_input[r["input_id"]] and any(
        role["role"] in {"limited-adopt", "inherited-limited"} for role in roles_by_input[r["input_id"]]
    )) for r in rows):
        raise RuntimeError("positive group coverage differs from A/C source-role map")

    fragment = {
        "schema_version": 2,
        "source_critical_sha256": current_critical_sha,
        "input_locks": list(pipeline.M2_EXTERNAL_INPUT_LOCKS),
        "tp_source_migration": {
            "from_critical_sha256": pipeline.M2_EXTERNAL_TP_CRITICAL,
            "to_critical_sha256": current_critical_sha,
            "rationale": "继承已完成TP1–TP4的实际证据、版本、声源、条件与限制；仅沿construction AF047至D758迁移现有锚，不重做TP。",
            "evidence": [tp_ref, ref_for(CRITICAL_PATH)],
        },
        "prior_snapshot": None,
        "dispositions": groups,
        "notes": (
            "F198 partial fragment: 198 declared inputs (177 NOM, 21 TP); not full-pool coverage or acceptance. "
            "Positive links inherit only the exact locked P/C/A decisions. TP-only external_claims remain embedded "
            "without creating NOM rows. Withdrawals, comparisons and screening-only records are not positive claims. "
            "This is not a PROJECT receipt, formal assembly, or M2 acceptance."
        ),
    }

    payload = JOB / "payload"
    origins_path = payload / "chinese-origins.tsv"
    sources_path = payload / "sources.tsv"
    fragment_path = payload / "input-dispositions.fragment.json"
    write_tsv(origins_path, pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"], origins)
    write_tsv(sources_path, pipeline.RESEARCH_SOURCE_HEADER, source_rows)
    write_json(fragment_path, fragment)

    # Bind every reused / new source ID and verify its text projection with the
    # standard current pipeline, scoped exactly to these 198 declared inputs.
    _, existing_sources_again = read_tsv(EXISTING_SOURCES_PATH)
    source_path_by_id = {row["source_id"]: row for row in existing_sources_again}
    for row in source_rows:
        if row["source_id"] in source_path_by_id:
            raise RuntimeError(f"F198 source ID collides with the official registry: {row['source_id']}")
        source_path_by_id[row["source_id"]] = row
    scoped_keys = [group["input_ids"][0] for group in groups]
    full_census = pipeline.m2_external_input_census(owners_all)
    missing = [key for key in scoped_keys if key not in full_census]
    if missing:
        raise RuntimeError(f"declared F198 inputs are absent from the standard census: {missing[:8]}")
    scoped_census = {key: full_census[key] for key in scoped_keys}
    scoped_item_ids = sorted({item_id for group in groups for item_id in group["item_ids"]})
    scoped_owners = {item_id: owners_all[item_id] for item_id in scoped_item_ids}
    tables = {
        "chinese-origins": origins,
        "name-analysis": [],
        "forms": forms,
        "dossiers": [],
    }
    for group in groups:
        if "inherited_chain" not in group:
            continue
        _, errors = pipeline._validate_m2_external_inherited_chain(
            group,
            item_owners=scoped_owners,
            tables=tables,
            source_metadata=source_rows_by_id,
            evidence_refs={(ref["path"], ref["sha256"]) for ref in group["evidence"]},
            group_anchors={entry["anchor"]: entry["sha256"] for entry in group["local_anchors"]},
            input_anchors={key: value["anchor"] for key, value in scoped_census.items() if value.get("tp")},
            receipts=None,
        )
        if errors:
            raise RuntimeError("standard inherited-chain validation rejected F198: " + " | ".join(errors[:10]))

    validation_tmp = JOB / "_validation"
    validation_tmp.mkdir(exist_ok=True)
    merged_sources_path = validation_tmp / "sources.tsv"
    write_tsv(merged_sources_path, pipeline.RESEARCH_SOURCE_HEADER, list(source_path_by_id.values()))
    screening_ref = ref_for(fragment_path)
    manifest = {"source_critical_sha256": current_critical_sha, "screening_evidence": screening_ref}
    original_census = pipeline.m2_external_input_census
    pipeline.m2_external_input_census = lambda _owners: scoped_census
    try:
        local_report = pipeline.validate_m2_external_screening(
            manifest,
            current_critical_sha,
            item_owners=scoped_owners,
            tables=tables,
            context_anchors=anchors,
            research_sources_path=merged_sources_path,
            receipts=None,
        )
    finally:
        pipeline.m2_external_input_census = original_census
    if not local_report.get("valid") or not local_report.get("complete") or local_report.get("errors"):
        raise RuntimeError("standard scoped M2 screening validation failed: " + " | ".join(local_report.get("errors", [])[:12]))
    full_report = pipeline.validate_m2_external_screening(
        manifest,
        current_critical_sha,
        item_owners=owners_all,
        tables=tables,
        context_anchors=anchors,
        research_sources_path=merged_sources_path,
        receipts=None,
    )
    if full_report.get("valid") or full_report.get("complete"):
        raise RuntimeError("F198 fragment unexpectedly passed the full-pool M2 validator")
    if not any("M2 screening missing inputs" in error for error in full_report.get("errors", [])):
        raise RuntimeError("full-pool validation failed outside the expected unfilled-input condition: " + " | ".join(full_report.get("errors", [])[:10]))
    if validation_tmp.resolve().parent != JOB.resolve():
        raise RuntimeError("temporary validation directory escaped the current job")
    shutil.rmtree(validation_tmp)

    # Recheck assignments: accepted source roles only; no withdrawn/comparison
    # role enters the claims, and TP-only rows remain embedded rather than NOM.
    role_link_count = sum(len([r for r in roles_by_input[row["input_id"]] if r["role"] in {"limited-adopt", "inherited-limited"}]) for row in rows)
    tp_positive = sum(len(tp_claims_by_input[key]) for key in tp_claims_by_input)
    coverage_report = {
        "status": "scoped-production-and-source-mapping-complete; not accepted",
        "graph_sha256": GRAPH_SHA256,
        "input_count": len(rows),
        "NOM_count": NOM_INPUTS,
        "TP_count": TP_INPUTS,
        "scope_batch_counts": dict(sorted(Counter(norm_batch(row["batch"]) for row in rows).items())),
        "positive_source_key_input_links": role_link_count,
        "positive_TP_external_claims": tp_positive,
        "positive_NOM_origin_rows": len(origins),
        "source_rows": len(source_rows),
        "groups": len(groups),
        "group_ids": [group["group_id"] for group in groups],
        "ZHOR_id_range_used": [origins[0]["claim_id"], origins[-1]["claim_id"]] if origins else [],
        "source_id_range_used": [source_rows[0]["source_id"], source_rows[-1]["source_id"]] if source_rows else [],
        "excluded_source_key_roles_positive_count": 0,
        "PCA_chain_ids": {batch: {role: chain["refs"][role]["task_id"] for role in ("P", "C", "A")} for batch, chain in chains.items()},
        "current_task_identity": "not self-assigned; host binds this job from its thread.started record",
        "receipt_created": False,
        "formal_acceptance": False,
        "full_pool_complete": False,
    }
    local_validation_summary = {
        "valid": local_report.get("valid"),
        "complete": local_report.get("complete"),
        "input_total": local_report.get("input_total"),
        "disposed_inputs": local_report.get("disposed_inputs"),
        "external_required_inputs": local_report.get("external_required_inputs"),
        "external_satisfied_inputs": local_report.get("external_satisfied_inputs"),
        "input_census_sha256": local_report.get("input_census_sha256"),
        "screening_sha256": local_report.get("screening_sha256"),
        "error_count": len(local_report.get("errors", [])),
        "errors": local_report.get("errors", []),
    }
    full_validation_summary = {
        "valid": full_report.get("valid"),
        "complete": full_report.get("complete"),
        "input_total": full_report.get("input_total"),
        "disposed_inputs": full_report.get("disposed_inputs"),
        "missing_outside_scope": max(0, int(full_report.get("input_total", 0)) - int(full_report.get("disposed_inputs", 0))),
        "input_census_sha256": full_report.get("input_census_sha256"),
        "screening_sha256": full_report.get("screening_sha256"),
        "expected_incomplete_reason": "M2 screening inputs outside this F198 fragment are not included",
        "error_count": len(full_report.get("errors", [])),
        "error_categories": sorted({error.split(":", 1)[0] for error in full_report.get("errors", [])}),
    }
    write_json(payload / "coverage.json", coverage_report)
    write_json(payload / "scope.json", coverage)
    write_json(payload / "source-coverage.json", source_audit)
    write_json(payload / "validation.local.json", local_validation_summary)
    write_json(payload / "validation.full-pool-incomplete.json", full_validation_summary)
    write_json(payload / "input-locks.json", {
        "graph": evidence_graph,
        "inputs": [{"path": path, "sha256": digest} for path, digest in sorted(input_hashes.items())],
        "graph_input_hash_drift": input_hash_drift,
        "additional_inherited_source_adjudications": [{"path": path, "sha256": digest} for path, digest in sorted(prior_hashes.items())],
        "PCA": {batch: chain["refs"] for batch, chain in chains.items()},
    })
    write_json(payload / "task-chains.json", {batch: chain["refs"] for batch, chain in chains.items()})
    write_json(payload / "source-key-map.json", {
        f"{batch}/{key}": {"units": units, "source_ids": [source_id_by_unit[(batch, key, unit)] for unit in units]}
        for (batch, key), units in sorted(units_by_pair.items())
    })
    write_json(payload / "pipeline-report.json", {
        "standard_pipeline_sha256": PIPELINE_SHA256,
        "scoped_result": local_validation_summary,
        "full_pool_result": full_validation_summary,
    })

    # Human-readable summary is generated only from the verified artifacts.
    source_hash = sha256(sources_path)
    origins_hash = sha256(origins_path)
    fragment_hash = sha256(fragment_path)
    handoff = f"""# F198 payload handoff

Status: complete scoped payload; proposed only. This is not a PROJECT receipt, formal assembly, M2 acceptance, or self-assigned task signature. The host binds this job's real identity from `thread.started`.

## Scope and locks

- Graph: `{GRAPH_SHA256}` (`data/nomenclature/discovery/r1-20261004-four-cultural.mechanical-draft.json`).
- Exact inputs: 198 total (177 NOM, 21 TP); groups `{groups[0]['group_id']}` through `{groups[-1]['group_id']}`.
- Four batch counts: {", ".join(f"{batch}={count}" for batch, count in sorted(Counter(norm_batch(row['batch']) for row in rows).items()))}.
- Positive source-key/input links: {role_link_count}; new Chinese-origin rows: {len(origins)}; F198 source rows: {len(source_rows)}.
- TP positive links: {tp_positive}; these remain embedded `external_claims` and create no NOM rows.
- ZHOR IDs: `{coverage_report['ZHOR_id_range_used'][0]}`–`{coverage_report['ZHOR_id_range_used'][1]}`. Source IDs: `{coverage_report['source_id_range_used'][0]}`–`{coverage_report['source_id_range_used'][1]}`.
- Pipeline: `{PIPELINE_SHA256}`.

## Payload hashes

- `payload/chinese-origins.tsv`: `{origins_hash}`
- `payload/sources.tsv`: `{source_hash}`
- `payload/input-dispositions.fragment.json`: `{fragment_hash}`

## Validation and limits

The standard `validate_m2_external_screening` accepts the 198-input scoped fixture: `valid={str(local_report.get('valid')).lower()}`, `complete={str(local_report.get('complete')).lower()}`, {local_report.get('disposed_inputs')}/{local_report.get('input_total')} scoped inputs. The full-pool report remains incomplete because the other M2 inputs are outside this job. This validation is mechanical and does not confer literary or M2 acceptance.

The graph's recorded dependency hashes for `data/nomenclature/schema.md`, `scripts/novel_pipeline.py`, and `data/nomenclature/items.tsv` predate current workspace bytes. `payload/input-locks.json` records both sides. The explicitly current pipeline and candidate item/form hashes were separately verified; the graph itself and all four P/C/A artifact locks match exactly.

Each row inherits its original locked P/C/A chain and exact C member line. Positive source facts use the C source record and its actual qualification; original access dates and any source limitations are preserved. A's specific EXT-13 source difference removes the historical Fengshen 43 link and retains the adopted MOE/DaoInfo evidence. S28 is registered as a Chinese scripture edition, not a critical edition. C25 is an institutional museum record, not treated as peer-reviewed research. Withdrawals, comparisons and screening-only rows have no positive claim chain.

No external research, English candidate, formal receipt, or mainline write occurred. See `payload/coverage.json`, `payload/source-coverage.json`, `payload/input-locks.json`, and the two validation reports for row-level provenance.
"""
    (JOB / "handoff.md").write_text(handoff, encoding="utf-8", newline="\n")

    output_paths = [path for path in JOB.rglob("*") if path.is_file()
                    and path.name not in {"stdout.jsonl", "stderr.log", "prompt.txt", "request.json", "result.md", "artifact-hashes.json"}
                    and "_validation" not in path.parts]
    hashes = [{"path": path.relative_to(JOB).as_posix(), "sha256": sha256(path), "bytes": path.stat().st_size}
              for path in sorted(output_paths)]
    write_json(JOB / "artifact-hashes.json", {
        "status": "generated-local-artifact-locks; not acceptance",
        "count": len(hashes),
        "files": hashes,
    })
    print(json.dumps({
        "status": "complete-scoped-payload",
        "groups": len(groups),
        "inputs": len(rows),
        "positive_links": role_link_count,
        "origins": len(origins),
        "TP_external_claims": tp_positive,
        "sources": len(source_rows),
        "local_valid": local_report.get("valid"),
        "local_complete": local_report.get("complete"),
        "full_complete": full_report.get("complete"),
        "artifact_hash_count": len(hashes),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
