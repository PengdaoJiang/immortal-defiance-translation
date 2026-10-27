#!/usr/bin/env python3
"""Rebuild the L499B 219-input M2 attachment fragment from locked inputs."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
OUT = JOB / "payload"
MAPS = [
    {
        "name": "titles",
        "path": "data/nomenclature/discovery/r1-20261004-late-titles74.mechanical-map.json",
        "sha256": "EA1E7E1497F4BC225607725E2A5225D40E29C4E74C4F313F3B2C66C245273B1A",
        "p": {
            "path": "data/nomenclature/discovery/r1-20261004-late-titles.producer.md",
            "sha256": "9A27A73E6348218060049C9EC6F9EED26EBDBBF1E81F734880508F34CEF8AB66",
            "task_id": "01a10345-7588-7ee2-bff0-6df5fb53f8f9",
        },
        "c_task": "01a10368-6e77-7ce3-82e6-5733ce019edc",
        "a_task": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "a_excerpt": "采用独立C的52项限域保留、3项撤本次挂接、19项不追加。",
    },
    {
        "name": "social",
        "path": "data/nomenclature/discovery/r1-20261004-social83.mechanical-map.json",
        "sha256": "EA7C2504DF058C7C70AC7CF226C043EA6561F49DE9D50C8234B2B0251DE4CFD1",
        "p": {
            "path": "data/nomenclature/discovery/r1-20261004-social-institutions.producer.md",
            "sha256": "76B27EAC08085132711D7F962DC4F969863F5341B5805C955F3F9E24FF6F98A3",
            "task_id": "01a10345-7588-7220-a79e-c8389da9880c",
        },
        "c_task": "01a10368-6e6a-7bd0-84b1-2eaad2b85d21",
        "a_task": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "a_excerpt": "裁定采用C的48项限保、7项撤本次关联、28项不追加及所有必要修正。",
    },
    {
        "name": "religion",
        "path": "data/nomenclature/discovery/r1-20261004-religion62.mechanical-map.json",
        "sha256": "D5703DA368A235ACED076D3AA56942C966A66552CFCAB298C9F359C8FF7537C1",
        "p": {
            "path": "data/nomenclature/discovery/r1-20261004-religious-remaining.producer.md",
            "sha256": "2909891BA2CE6D0213DC39F30FED27D43B60D37BBCEFA9D12C11748D0C18E267",
            "task_id": "01a10345-7593-7f10-b6e0-70b36d9a1389",
        },
        "c_task": "01a10368-6e69-78d2-98b0-f21753923b90",
        "a_task": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85",
        "a_excerpt": "采用本批独立反审的明确限用、辨义和撤挂决定；不将通名构件自动提升为整词典源，不恢复无益的神道、祖先或身体转化研究。",
    },
]

ITEMS_PATH = ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature/items.tsv"
FORMS_PATH = ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature/forms.tsv"
CRITICAL_PATH = ROOT / "build/zh-critical.txt"
PIPELINE_PATH = ROOT / "scripts/novel_pipeline.py"
TASK_PIPELINE_SHA256 = "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294"
TASK_ITEMS_SHA256 = "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF"
TASK_FORMS_SHA256 = "4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04"
TASK_CRITICAL_SHA256 = "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00"
COSMOLOGY_A = {
    "path": "data/nomenclature/discovery/r1-20261004-cosmology-components.adjudication.md",
    "sha256": "EEF5CEEDEE83F1CA661ED91D4E5994032ACDDFAE007E6376CBA563F2C6E800A1",
}
COSMOLOGY_C = {
    "path": "data/nomenclature/discovery/r1-20261004-cosmology-components.counter-review.md",
    "sha256": "92995ECD4E028FD318F7E7B50EAF5BD59F698F780AA25F9A201C9DEC96BF2B01",
}
L499B_CLAIM_START = 12752
L499B_CLAIM_END = 14251
L499B_SOURCE_PREFIX = "SRC-M2-L499B-"


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest().upper()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def sha256_text(value: str) -> str:
    return sha256_bytes(value.encode("utf-8"))


def require_hash(path: Path, expected: str) -> None:
    actual = sha256_file(path)
    if actual != expected:
        raise RuntimeError(f"locked input hash mismatch: {path} expected {expected}, got {actual}")


def ref(path: str, digest: str) -> dict[str, str]:
    return {"path": path, "sha256": digest}


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames is None:
            raise RuntimeError(f"missing TSV header: {path}")
        return list(reader.fieldnames), list(reader)


def write_tsv(path: Path, header: tuple[str, ...] | list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(header), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def one_line(value: Any) -> str:
    if value is None:
        return ""
    return str(value).replace("\r", " ").replace("\n", " ").replace("\t", " ")


def date_list(value: Any) -> list[str]:
    if isinstance(value, list):
        raw = " ".join(str(x) for x in value)
    else:
        raw = str(value or "")
    return list(dict.fromkeys(re.findall(r"20\d{2}-\d{2}-\d{2}", raw)))


def input_id(row: dict[str, Any], batch: str) -> str:
    return str(row["id"] if batch == "titles" else row["input_id"] if batch == "social" else row["nom_id"])


def c_row(row: dict[str, Any], batch: str) -> str:
    return str(row["original_c_row_verbatim"] if batch == "titles" else row["C_row_markdown"] if batch == "social" else row["c_row_markdown"])


def local_boundary(row: dict[str, Any], batch: str) -> str:
    return str(row["local_boundary_verbatim"] if batch == "titles" else row["local_boundary_text"] if batch == "social" else row["c_conclusion_zh"])


def disposition(row: dict[str, Any], batch: str) -> str:
    return str(row["original_c_disposition"] if batch == "titles" else row["c_disposition"])


def source_keys(row: dict[str, Any]) -> list[str]:
    return [str(value) for value in row.get("source_keys", [])]


def withdrawn_keys(row: dict[str, Any], batch: str, source_map: dict[str, dict[str, Any]], item_id: str) -> set[str]:
    result = set(str(x) for x in row.get("withdrawn_source_keys", []))
    result.update(str(x) for x in row.get("non_adopted_source_keys", []))
    if batch == "social":
        # The map carries old-source withdrawals separately from input source_keys.
        result.update(x for x in row.get("historical_refs_not_adopted", []) if x in source_map)
        result.update(x for x in row.get("retract_old_claim_ids", []) if x in source_map)
    for key in list(source_keys(row)):
        record = source_map.get(key, {})
        if item_id in record.get("withdrawn_input_ids", []):
            result.add(key)
        # A partially withdrawn source can remain only where the locked C row
        # explicitly carries an application for this member.
        if item_id in record.get("partially_withdrawn_input_ids", []):
            if not re.search(rf"(?<![A-Za-z0-9]){re.escape(key)}(?=.{0,45}(?:保|限|用|背景|采用))", c_row(row, batch)):
                result.add(key)
    return result


def exact_line_scope(text: str, expected: str, artifact: dict[str, str]) -> dict[str, Any]:
    lines = text.splitlines(keepends=True)
    matches = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == expected]
    if len(matches) != 1:
        raise RuntimeError(f"C member line must occur exactly once: found {len(matches)}: {expected}")
    index = matches[0]
    return {"artifact": artifact, "start_line": index + 1, "end_line": index + 1, "sha256": sha256_text(lines[index])}


def map_sources(doc: dict[str, Any], batch: str) -> dict[str, dict[str, Any]]:
    values: dict[str, dict[str, Any]] = {}
    for source in doc["sources"]:
        key = str(source.get("source_key", source.get("symbol", source.get("key", ""))))
        if not key or key in values:
            raise RuntimeError(f"missing or duplicate source key in {batch}: {key}")
        values[key] = source
    return values


def map_key_used_as_contrast(row: dict[str, Any], batch: str, key: str, source: dict[str, Any]) -> bool:
    """Keep comparison/anti-confusion sources in the disposition prose, not as positive claims."""
    if batch == "religion":
        role = str((row.get("source_key_roles") or {}).get(key, ""))
        if role and any(term in role for term in ("不支持" , "不为", "仅作涅槃整词边界", "辨义；不为")):
            return True
        if disposition(row, batch) in {"辨义", "撤挂", "不增"}:
            return True
        item_id = input_id(row, batch)
        source_apps = source.get("adopted_chinese_applications", [])
        app = next((str(x.get("proposition_zh", "")) for x in source_apps if x.get("nom_id") == item_id), "")
        if key == "R24" and app and "只防" in app:
            return True
        if key == "R21" and app and ("只提醒" in app or "不把冥府" in app):
            return True
        if key == "R13" and item_id == "NOM-002751":
            return True
        if key == "R12" and item_id in {"NOM-002445", "NOM-002446"}:
            return True
        if key in {"R05", "R06"} and item_id == "NOM-000314":
            return True
        if key == "R04" and item_id in {"NOM-002590", "NOM-002591", "NOM-002592", "NOM-002595", "NOM-002690"}:
            # These rows preserve the unselected competition sense, not a
            # positive doctrinal application. R04 remains emitted for NOM-002243.
            return True
    if batch == "social":
        text = c_row(row, batch)
        # A source explicitly labelled as nearby context or a counterexample is
        # not promoted into a claim about this input's name.
        pattern = rf"{re.escape(key)}(?:仅|只)(?:作|为|限|用|在|排|保留|说明|提醒|防)"
        if re.search(pattern, text):
            return True
        if re.search(rf"(?:撤|删除|不采用|不挂)[^|]{{0,30}}{re.escape(key)}", text):
            return True
    return False


def selected_keys(row: dict[str, Any], batch: str, sources: dict[str, dict[str, Any]], item_id: str) -> tuple[list[str], list[str], list[str]]:
    withdrawn = withdrawn_keys(row, batch, sources, item_id)
    original = source_keys(row)
    selected: list[str] = []
    contrast: list[str] = []
    for key in original:
        if key not in sources:
            raise RuntimeError(f"{item_id}: source key absent from locked source map: {key}")
        if key in withdrawn:
            continue
        if map_key_used_as_contrast(row, batch, key, sources[key]):
            contrast.append(key)
        else:
            selected.append(key)
    return selected, sorted(withdrawn), contrast


def urls_for_source(source: dict[str, Any], batch: str, key: str, item_id: str) -> list[dict[str, str]]:
    """Return source components actually adopted for this member, with local qualifications."""
    if batch == "titles":
        raw = source.get("urls", [])
        return [{"url": str(x["url"]), "title": str(x.get("title", key)), "kind_hint": ""} for x in raw]
    if batch == "social":
        return [{"url": str(source["url"]), "title": str(source["title"]), "kind_hint": ""}]

    urls = [str(x) for x in source.get("locator_or_url", [])]
    # Some compact religion source rows summarize multiple unrelated locators.
    # Restrict each emitted source to the exact source the locked C says it used.
    explicit: dict[tuple[str, str], list[tuple[str, str, str]]] = {
        ("R08", "NOM-000299"): [
            ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=63887&la=1&powerMode=0", "教育部〈六欲〉ID63887", ""),
            ("https://deerpark.app/cbeta/T1916/9", "《释禅波罗蜜次第法门》卷九第三方CBETA文本转录", "third-party-scripture-transcription"),
        ],
        ("R11", "NOM-001684"): [("https://dict.revised.moe.edu.tw/dictView.jsp?ID=5564&la=0&powerMode=0", "教育部〈劫〉ID5564", "")],
        ("R11", "NOM-003276"): [("https://dict.revised.moe.edu.tw/dictView.jsp?ID=5564&la=0&powerMode=0", "教育部〈劫〉ID5564", "")],
        ("R11", "NOM-003320"): [("https://dict.revised.moe.edu.tw/dictView.jsp?ID=5564&la=0&powerMode=0", "教育部〈劫〉ID5564", "")],
        ("R11", "NOM-003222"): [
            ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=5564&la=0&powerMode=0", "教育部〈劫〉ID5564", ""),
            ("https://www.chinawriter.com.cn/n1/2026/0603/c404027-40733090.html", "邓韵娜当代网络文学研究文章", "contemporary-genre-article"),
        ],
        ("R13", "NOM-002242"): [("https://dict.revised.moe.edu.tw/dictView.jsp?ID=67041&q=1&word=%E8%BC%AA%E8%BF%B4", "教育部〈轮回〉ID67041", "")],
        ("R13", "NOM-002243"): [("https://dict.revised.moe.edu.tw/dictView.jsp?ID=67041&q=1&word=%E8%BC%AA%E8%BF%B4", "教育部〈轮回〉ID67041", "")],
        ("R13", "NOM-002595"): [("https://dict.revised.moe.edu.tw/dictView.jsp?ID=67041&q=1&word=%E8%BC%AA%E8%BF%B4", "教育部〈轮回〉ID67041", "")],
        ("R13", "NOM-003000"): [("https://dict.revised.moe.edu.tw/dictView.jsp?ID=67041&q=1&word=%E8%BC%AA%E8%BF%B4", "教育部〈轮回〉ID67041", "")],
        ("R13", "NOM-003001"): [("https://dict.revised.moe.edu.tw/dictView.jsp?ID=67041&q=1&word=%E8%BC%AA%E8%BF%B4", "教育部〈轮回〉ID67041", "")],
        ("R20", "NOM-002422"): [
            ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=127388&la=0&powerMode=0", "教育部〈十八层地狱〉ID127388", ""),
            ("https://dlbs.liberal.ntu.edu.tw/BDLM/sutra/html/T13/T13n0412.htm", "臺大保存《地藏菩萨本愿经》电子文本", "inherited-scripture-transcription"),
        ],
        ("R26", "NOM-002435"): [
            ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=64126&la=0&powerMode=0", "教育部〈莲台〉ID64126", ""),
            ("https://raw.githubusercontent.com/cbeta-git/xml-p5/master/T/T10/T10n0293.xml", "CBETA P5 XML《大方广佛华严经》T10n0293", "cbeta-p5-scripture-xml"),
        ],
        ("R27", "NOM-002450"): [
            ("https://raw.githubusercontent.com/cbeta-git/xml-p5a/master/T/T09/T09n0278.xml", "CBETA P5a XML《大方广佛华严经》T09n0278", "cbeta-p5a-scripture-xml"),
        ],
        ("R29", "NOM-003053"): [
            ("https://www.cyut.edu.tw/~fmlee/To_become_Buddha/T1564/T1564_24.html", "个人整理《中论》观四谛品第二十四转录页", "personal-classical-text-transcription"),
            ("https://www.zgfxy.cn/yjcg/zgx/fy/40znxqjnc/content_979", "中国佛学院理净《简述〈中论〉空的思想》", "institutional-scholarly-article"),
        ],
        ("R34", "NOM-003055"): [
            ("https://raw.githubusercontent.com/cbeta-git/xml-p5/master/T/T33/T33n1705.xml", "CBETA P5 XML《仁王护国般若经疏》T33n1705", "cbeta-p5-scripture-xml"),
        ],
    }
    if (key, item_id) in explicit:
        return [{"url": url, "title": title, "kind_hint": hint} for url, title, hint in explicit[(key, item_id)]]
    if key == "R13":
        urls = [u for u in urls if "ID=67041" in u and "63768" not in u]
    if key == "R26":
        return []
    if key == "R27":
        return []
    if key == "R34":
        return []
    # Other multi-entry rows represent a single dictionary page or a locative
    # source set; only use URLs explicitly present in the current C map.
    if not urls:
        raise RuntimeError(f"{item_id}/{key}: no adopted locator in current source map")
    return [{"url": urls[0], "title": key, "kind_hint": ""}]


def source_class(url: str, title: str, hint: str, batch: str, source_key: str) -> tuple[str, str, str, str]:
    host = (urlparse(url).hostname or "").lower()
    if host in {"dict.revised.moe.edu.tw", "dict.concised.moe.edu.tw", "sutian.moe.edu.tw"}:
        return "institutional-terminology", "dictionary", "institutional", "教育部《重编国语辞典修订本》"
    if host == "deerpark.app":
        return "primary-source", "third-party-scripture-transcription", "primary", "deerpark 第三方CBETA文本转录阅读页"
    if host == "raw.githubusercontent.com" and ("cbeta" in url.lower() or "xml-p5" in url.lower()):
        return "primary-source", "scripture-edition", "primary", "CBETA XML 发布文本"
    if host == "zh.wikisource.org":
        return "primary-source", "classical-text-transcription", "primary", "维基文库固定版中文转录"
    if host == "tripitaka.cbeta.org":
        return "primary-source", "buddhist-canon-web-edition", "primary", "CBETA 汉文藏经网页"
    if host == "dlbs.liberal.ntu.edu.tw":
        return "primary-source", "institutional-scripture-transcription", "primary", "台湾大学佛学数位图书馆"
    if host in {"glossaries.dila.edu.tw", "zh.daoinfo.org", "pedia.cloud.edu.tw"}:
        return "authoritative-reference", "institutional-reference", "institutional", "佛学／道教／教育机构中文参考资料"
    if host == "ir.library.osaka-u.ac.jp":
        return "scholarly-monograph", "monograph", "scholarly", "大阪大学学术研究双书"
    if host == "zdic.net":
        return "authoritative-reference", "third-party-dictionary-aggregation", "institutional", "汉典页面所引《国语辞典》栏目；平台为第三方聚合站"
    if host.endswith(".gov.cn") or host.endswith(".gov.tw") or host.endswith(".npm.gov.tw"):
        return "authoritative-reference", "governmental-or-museum-reference", "institutional", "政府／公共文化机构页面"
    if host == "www.npm.gov.tw":
        return "authoritative-reference", "museum-collection-reference", "institutional", "国立故宫博物院"
    if host == "www.cdstm.cn":
        return "authoritative-reference", "popular-science-article", "institutional", "中国数字科技馆《百科知识》栏目"
    if host == "www.chinawriter.com.cn":
        return "authoritative-reference", "contemporary-genre-article", "scholarly", "中国作家网中文研究文章"
    if host == "www.cyut.edu.tw":
        return "authoritative-reference", "personal-classical-text-transcription", "scholarly", "朝阳科技大学个人整理页"
    if host == "www.zgfxy.cn":
        return "authoritative-reference", "institutional-scholarly-article", "institutional", "中国佛学院研究成果页面"
    if host == "tcmb.culture.tw":
        return "authoritative-reference", "museum-collection-catalog", "institutional", "文化部典藏网汇入国家文化记忆库；国立体育大学体育博物馆藏品"
    if host == "ctext.org":
        return "primary-source", "classical-text-web-transcription", "primary", "中国哲学书电子化计划"
    raise RuntimeError(f"unclassified adopted source host {host!r} for {batch}/{source_key}: {url}")


def source_title_and_owner(source: dict[str, Any], batch: str, key: str, variant: dict[str, str], owner_default: str) -> tuple[str, str]:
    if batch == "titles":
        return variant["title"], owner_default
    if batch == "social":
        return str(source["title"]), owner_default
    return variant["title"], owner_default


def source_dates(source: dict[str, Any], batch: str, key: str, variant: dict[str, str]) -> list[str]:
    if batch == "titles":
        return date_list(source.get("access_date"))
    if batch == "social":
        return date_list(source.get("access_date"))
    if (key, variant["url"]) == ("R20", "https://dict.revised.moe.edu.tw/dictView.jsp?ID=127388&la=0&powerMode=0"):
        return ["2026-10-04"]
    if (key, variant["url"]) == ("R20", "https://dlbs.liberal.ntu.edu.tw/BDLM/sutra/html/T13/T13n0412.htm"):
        return ["2026-10-03"]
    dates = date_list(source.get("access_dates_as_recorded", []))
    if not dates:
        # A month/day-qualified date in the cited C entry is still evidence;
        # the generator fails closed if it cannot recover one.
        dates = date_list(source.get("counter_review_entry_zh", ""))
    return dates


def source_fact(source: dict[str, Any], batch: str, key: str, item_id: str, variant: dict[str, str]) -> str:
    if batch == "religion":
        overrides = {
            ("R08", "NOM-000299", "https://dict.revised.moe.edu.tw/dictView.jsp?ID=63887&la=1&powerMode=0"):
                "辞书记录一种佛教‘六欲’列法；此表是特定词义背景，不成为本书各场景欲念的统一分类。",
            ("R08", "NOM-000299", "https://deerpark.app/cbeta/T1916/9"):
                "第三方CBETA卷九转录列色欲、形貌欲、威仪姿态欲、言语音声欲、细滑欲、人相欲等六项；仅保该文本的具体列法，不认作CBETA官方版本或小说本地体系。",
            ("R11", "NOM-003222", "https://www.chinawriter.com.cn/n1/2026/0603/c404027-40733090.html"):
                "当代网络文学研究文章回顾修真叙事中的多重渡劫关口；仅作现代类型语境，不证明《仙逆》的直接来源或创作年代惯例。",
            ("R20", "NOM-002422", "https://dict.revised.moe.edu.tw/dictView.jsp?ID=127388&la=0&powerMode=0"):
                "教育部辞书记录‘十八层地狱’的民间痛苦世界词义；不把小说十八层轮回界认作现实宗教层级。",
            ("R20", "NOM-002422", "https://dlbs.liberal.ntu.edu.tw/BDLM/sutra/html/T13/T13n0412.htm"):
                "承接旧链中《地藏菩萨本愿经》的业报、受苦与刑苦母题；保电子文本的既有资格，不声称本轮重校经文，也不据此构造小说地狱地图。",
            ("R26", "NOM-002435", "https://dict.revised.moe.edu.tw/dictView.jsp?ID=64126&la=0&powerMode=0"):
                "辞书莲台词义可辨佛教莲花座图像；不证本书八叶仪轨、摘瓣术或作者直接借经。",
            ("R26", "NOM-002435", "https://raw.githubusercontent.com/cbeta-git/xml-p5/master/T/T10/T10n0293.xml"):
                "CBETA P5 XML《大方广佛华严经》T10n0293卷五相关段确有如来结跏趺坐于宝莲华座；文本图像只作有限对照。",
            ("R27", "NOM-002450", "https://raw.githubusercontent.com/cbeta-git/xml-p5a/master/T/T09/T09n0278.xml"):
                "CBETA P5a XML《大方广佛华严经》T09n0278卷六有微尘现无量刹的相邻图像；不证明小说‘一木，一界’直接出自该经。",
            ("R29", "NOM-003053", "https://www.cyut.edu.tw/~fmlee/To_become_Buddha/T1564/T1564_24.html"):
                "个人整理的《中论》转录、科判材料仅支持所列论颂的有限语境；不冒称直接校核CBETA底本或代表佛教唯一解释。",
            ("R29", "NOM-003053", "https://www.zgfxy.cn/yjcg/zgx/fy/40znxqjnc/content_979"):
                "理净文章提供其作者对《中论》空义的解释；只用于NOM-003053有限论域，不替王林自述定成宗派标准答案。",
            ("R34", "NOM-003055", "https://raw.githubusercontent.com/cbeta-git/xml-p5/master/T/T33/T33n1705.xml"):
                "CBETA P5 XML《仁王护国般若经疏》卷三0265c18—21出现‘真空妙有’及动静问答语境；这是本C新核文本，不倒署旧审查。",
        }
        if (key, item_id, variant["url"]) in overrides:
            return overrides[(key, item_id, variant["url"])]
        return str(source.get("counter_review_qualification_zh") or source.get("producer_source_definition_zh") or "").strip()
    if batch == "titles":
        raw = str(source.get("narrow_sense_and_limits", ""))
        return raw.split("；", 1)[0].strip() or raw
    if batch == "social":
        raw = str(source.get("narrow_sense_and_limits", ""))
        # Keep the factual scope and its limits together; do not upgrade a
        # local custom, dictionary quotation or web excerpt into a universal rule.
        return raw.strip() or str(source.get("qualification", ""))
    return ""


def source_app_text(source: dict[str, Any], item_id: str, batch: str) -> str:
    if batch == "religion":
        app = next((x for x in source.get("adopted_chinese_applications", []) if x.get("nom_id") == item_id), None)
        if app:
            return str(app.get("proposition_zh", ""))
    return ""


def source_record_text(source: dict[str, Any], batch: str) -> str:
    if batch == "titles":
        return str(source.get("c_source_definition_verbatim", ""))
    if batch == "social":
        return "；".join(x for x in (str(source.get("locator", "")), str(source.get("qualification", "")), str(source.get("narrow_sense_and_limits", ""))) if x)
    return "；".join(x for x in (str(source.get("counter_review_entry_zh", "")), str(source.get("counter_review_qualification_zh", ""))) if x)


def lineage_for(batch: str, key: str, title: str, fact: str, app: str, url: str) -> str:
    text = " ".join((key, title, fact, app, url))
    if any(x in text for x in ("《抱朴子》", "外丹", "内丹", "炼丹")):
        return "alchemy"
    if any(x in text for x in ("儒家", "儒者", "荀子", "浩然之气", "大儒")):
        return "confucian"
    if any(x in text for x in ("医学", "中医", "医道", "岐黄")):
        return "medical"
    if any(x in text for x in ("佛教", "佛典", "佛经", "如来", "菩萨", "地狱", "业火", "六欲", "天魔", "心魔", "神通", "涅槃", "修罗", "轮回", "佛学院")):
        return "chinese-buddhist"
    if any(x in text for x in ("道教", "道家", "道士", "修仙", "修真", "天尊", "道号", "仙人", "玄天")):
        return "daoist-religious"
    if any(x in text for x in ("民俗", "小名", "祈愿", "绿林", "地方志", "folk")):
        return "folk"
    if any(x in text for x in ("现代", "当代", "类型", "网络文学")):
        return "modern"
    if (urlparse(url).hostname or "") == "zh.wikisource.org":
        return "classical"
    if batch == "social" and ("学术研究" in title or "文章" in title):
        return "institutional"
    return "institutional"


def claim_type_for(url: str, title: str, kind: str) -> str:
    if kind in {"scripture-edition", "third-party-scripture-transcription", "classical-text-transcription", "institutional-scripture-transcription", "classical-text-web-transcription"}:
        return "historical-sense"
    if (urlparse(url).hostname or "") in {"zh.wikisource.org", "ctext.org"}:
        return "historical-sense"
    return "established-sense"


def make_context_anchors(root: Path) -> dict[str, str]:
    paths = [
        root / "build/manifests/paragraphs.jsonl",
        root / "build/manifests/paratext.jsonl",
        root / "build/manifests/source-units.jsonl",
        root / "build/manifests/volumes.jsonl",
    ]
    anchors: dict[str, str] = {}
    for path in paths:
        if not path.is_file():
            continue
        with path.open("r", encoding="utf-8") as stream:
            for line in stream:
                item = json.loads(line)
                if "paragraph_id" in item and "zh_critical" in item:
                    anchors[item["paragraph_id"]] = item["zh_critical"]
                if "source_unit_id" in item and "heading_critical" in item:
                    anchors[f"{item['source_unit_id']}#heading"] = item["heading_critical"]
                if "volume_id" in item and "heading_critical" in item:
                    anchors[f"{item['volume_id']}#heading"] = item["heading_critical"]
    return anchors


def load_pipeline() -> Any:
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT / "scripts"))
    import novel_pipeline  # type: ignore
    return novel_pipeline


def source_variants_for_claim(batch: str, key: str, source: dict[str, Any], item_id: str) -> list[dict[str, str]]:
    return urls_for_source(source, batch, key, item_id)


def build_source_registry(
    rows_by_batch: dict[str, list[dict[str, Any]]],
    source_maps: dict[str, dict[str, dict[str, Any]]],
    selected_by_item: dict[str, list[tuple[str, str, str]]],
) -> tuple[list[dict[str, str]], dict[tuple[str, str, str], str], dict[tuple[str, str, str], dict[str, str]]]:
    components: dict[tuple[str, str, str], dict[str, Any]] = {}
    for batch, rows in rows_by_batch.items():
        for row in rows:
            item_id = input_id(row, batch)
            chosen, _withdrawn, _contrast = selected_by_item.get(item_id, ([], [], []))
            for key in chosen:
                source = source_maps[batch][key]
                for variant in source_variants_for_claim(batch, key, source, item_id):
                    uid = (batch, key, variant["url"])
                    components.setdefault(uid, {"batch": batch, "key": key, "source": source, "variant": variant, "items": set()})["items"].add(item_id)
    ordered = sorted(components, key=lambda x: (x[0], x[1], x[2]))
    refs: dict[tuple[str, str, str], str] = {}
    metadata: dict[tuple[str, str, str], dict[str, str]] = {}
    output: list[dict[str, str]] = []
    for index, uid in enumerate(ordered, start=1):
        batch, key, url = uid
        item = components[uid]
        source = item["source"]
        variant = item["variant"]
        tier, kind, authority, owner = source_class(url, variant["title"], variant.get("kind_hint", ""), batch, key)
        title, owner = source_title_and_owner(source, batch, key, variant, owner)
        dates = source_dates(source, batch, key, variant)
        if not dates:
            raise RuntimeError(f"no honest source access date for adopted source {batch}/{key}/{url}")
        source_id = f"{L499B_SOURCE_PREFIX}{index:03d}"
        refs[uid] = source_id
        qualification = source_record_text(source, batch)
        if batch == "religion" and key == "R08" and "deerpark.app" in url:
            qualification = "第三方CBETA文本转录阅读页；cosmology-components A说明其版本标注为站方自述，本项目未核对官方全卷同字。"
        if batch == "religion" and key == "R20" and "liberal.ntu.edu.tw" in url:
            qualification = "继承2026-10-03已裁来源资格；只作业报、受苦与刑苦母题背景，不称本轮重校经文。"
        all_urls = sorted({variant["url"] for associated_item in sorted(item["items"]) for variant in source_variants_for_claim(batch, key, source, associated_item)})
        notes = [f"原图键={key}", f"本批适用输入={','.join(sorted(item['items']))}", f"原访问日期记录={';'.join(date_list(source.get('access_date', source.get('access_dates_as_recorded', [])))) or ';'.join(dates)}", f"来源资格与限制={qualification}"]
        if len(all_urls) > 1:
            notes.append("同键分源后仅此行定位=" + url + "；该键其他独立来源=" + "；".join(x for x in all_urls if x != url))
        if batch == "religion" and key == "R08" and "deerpark.app" in url:
            notes.append("第三方CBETA文本转录，不标成CBETA官方发布或当日官方实读。")
        if batch == "social" and "zdic.net" in url:
            notes.append("汉典为第三方聚合页；C仅实读其《国语辞典》栏目，不把平台本身称为官方机构。")
        if batch == "social" and "npm.gov.tw" in url:
            notes.append("博物馆／机构页面；不因馆藏或研究说明将其标为同行评审。")
        if batch == "religion" and key == "R34":
            notes.append("本C实际新核CBETA P5 XML；不继承P误称的旧A已审标签。XML Revision日期为文本元数据，不是访问日。")
        if batch == "religion" and key in {"R26", "R27"}:
            notes.append("CBETA XML数字文本；只核所列段落，未作影像校勘；Revision字段不作本轮访问日。")
        if url == "https://zh.wikisource.org/w/index.php?oldid=2401928&title=%E6%8A%B1%E6%9C%B4%E5%AD%90%2F%E5%8D%B704":
            notes.append("《抱朴子·金丹》卷四属外物制药、土釜火炼及服丹的外丹语境；不得称内丹程序或本书火劫出处。")
        row_out = {
            "source_id": source_id,
            "tier": tier,
            "language": "zh",
            "source_kind": kind,
            "authority_level": authority,
            "title": one_line(title),
            "publisher_or_owner": owner,
            "locator": url,
            "accessed_at": dates[0],
            "allowed_use": one_line(qualification),
            "notes": one_line("；".join(notes)),
        }
        output.append(row_out)
        metadata[uid] = row_out
    # The religion map intentionally leaves S03 unkeyed rather than inventing
    # an R-key. The host task explicitly requires carrying its locked overlay.
    overlay_url = "https://zh.wikisource.org/w/index.php?oldid=2401928&title=%E6%8A%B1%E6%9C%B4%E5%AD%90%2F%E5%8D%B704"
    overlay_uid = ("religion", "S03-overlay", overlay_url)
    if any(item_id == "NOM-001684" for item_id in components.get(overlay_uid, {}).get("items", set())):
        raise RuntimeError("S03 overlay was unexpectedly inserted into the indexed source map")
    overlay_id = f"{L499B_SOURCE_PREFIX}{len(output) + 1:03d}"
    overlay_title = "《抱朴子·金丹》卷四固定版2401928"
    overlay_row = {
        "source_id": overlay_id,
        "tier": "primary-source",
        "language": "zh",
        "source_kind": "classical-text-transcription",
        "authority_level": "primary",
        "title": overlay_title,
        "publisher_or_owner": "维基文库固定版中文转录",
        "locator": overlay_url,
        "accessed_at": "2026-10-04",
        "allowed_use": "《抱朴子·金丹》卷四为外物制药、土釜火炼及服丹的外丹语境；只支持九转反复转炼的词族背景，不是内丹程序或本书火劫出处。",
        "notes": "既裁cosmology-components A的S03 overlay；该来源键在本批R/C索引中缺席，故保留为明确unkeyed support，不铸造地图source_key；未作影印校勘。",
    }
    output.append(overlay_row)
    refs[overlay_uid] = overlay_id
    metadata[overlay_uid] = overlay_row
    return output, refs, metadata


def build_claims_and_groups(
    pipeline: Any,
    rows_by_batch: dict[str, list[dict[str, Any]]],
    source_maps: dict[str, dict[str, dict[str, Any]]],
    map_docs: dict[str, dict[str, Any]],
    chain_by_batch: dict[str, dict[str, Any]],
    source_registry: list[dict[str, str]],
    source_refs: dict[tuple[str, str, str], str],
    source_metadata: dict[tuple[str, str, str], dict[str, str]],
    current_items: dict[str, dict[str, str]],
    context_anchors: dict[str, str],
    selected_by_item: dict[str, list[tuple[str, list[str], list[str]]]],
) -> tuple[list[dict[str, str]], list[dict[str, Any]], dict[str, list[str]], dict[str, list[str]], dict[str, list[str]], dict[str, str]]:
    origin_header = tuple(pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"])
    claim_rows: list[dict[str, str]] = []
    groups: list[dict[str, Any]] = []
    claim_ids_by_item: dict[str, list[str]] = {}
    source_ids_by_item: dict[str, list[str]] = {}
    contrast_by_item: dict[str, list[str]] = {}
    active_ids_by_item: dict[str, str] = {}
    source_row_by_id = {row["source_id"]: row for row in source_registry}
    claim_num = L499B_CLAIM_START
    global_group_index = 1
    for batch in ("titles", "social", "religion"):
        doc = map_docs[batch]
        source_map = source_maps[batch]
        chain = chain_by_batch[batch]
        c_text = (ROOT / chain["counter_review"]["artifact"]["path"]).read_text(encoding="utf-8")
        a_text = (ROOT / chain["adjudication"]["artifact"]["path"]).read_text(encoding="utf-8")
        for row in doc["inputs"]:
            item_id = input_id(row, batch)
            owner = current_items.get(item_id)
            if owner is None:
                raise RuntimeError(f"fixed input is missing from current candidate items: {item_id}")
            anchor = owner.get("context_anchor", "")
            if not anchor or anchor not in context_anchors:
                raise RuntimeError(f"current source anchor is missing: {item_id}/{anchor}")
            anchor_lock = {"anchor": anchor, "sha256": sha256_text(context_anchors[anchor])}
            chosen, withdrawn, contrast = selected_by_item[item_id]
            contrast_by_item[item_id] = contrast
            item_claims: list[str] = []
            item_source_ids: set[str] = set()
            for key in chosen:
                source = source_map[key]
                variants = source_variants_for_claim(batch, key, source, item_id)
                if not variants:
                    raise RuntimeError(f"{item_id}/{key}: selected positive source has no qualified locators")
                app = source_app_text(source, item_id, batch)
                for variant in variants:
                    uid = (batch, key, variant["url"])
                    if uid not in source_refs:
                        raise RuntimeError(f"source registry omits adopted source {uid}")
                    fact = source_fact(source, batch, key, item_id, variant)
                    if not fact:
                        raise RuntimeError(f"no fact text for adopted source {batch}/{key}/{item_id}/{variant['url']}")
                    source_id = source_refs[uid]
                    registry = source_row_by_id[source_id]
                    claim_id = f"ZHOR-{claim_num:06d}"
                    claim_num += 1
                    if claim_num - 1 > L499B_CLAIM_END:
                        raise RuntimeError("L499B claim reservation exhausted")
                    all_locator_text = source_record_text(source, batch)
                    if batch == "religion" and (key, item_id, variant["url"]) in {
                        ("R08", "NOM-000299", "https://dict.revised.moe.edu.tw/dictView.jsp?ID=63887&la=1&powerMode=0"),
                        ("R08", "NOM-000299", "https://deerpark.app/cbeta/T1916/9"),
                        ("R11", "NOM-003222", "https://www.chinawriter.com.cn/n1/2026/0603/c404027-40733090.html"),
                        ("R20", "NOM-002422", "https://dict.revised.moe.edu.tw/dictView.jsp?ID=127388&la=0&powerMode=0"),
                        ("R20", "NOM-002422", "https://dlbs.liberal.ntu.edu.tw/BDLM/sutra/html/T13/T13n0412.htm"),
                        ("R26", "NOM-002435", "https://dict.revised.moe.edu.tw/dictView.jsp?ID=64126&la=0&powerMode=0"),
                        ("R26", "NOM-002435", "https://raw.githubusercontent.com/cbeta-git/xml-p5/master/T/T10/T10n0293.xml"),
                        ("R27", "NOM-002450", "https://raw.githubusercontent.com/cbeta-git/xml-p5a/master/T/T09/T09n0278.xml"),
                        ("R29", "NOM-003053", "https://www.cyut.edu.tw/~fmlee/To_become_Buddha/T1564/T1564_24.html"),
                        ("R29", "NOM-003053", "https://www.zgfxy.cn/yjcg/zgx/fy/40znxqjnc/content_979"),
                        ("R34", "NOM-003055", "https://raw.githubusercontent.com/cbeta-git/xml-p5/master/T/T33/T33n1705.xml"),
                    }:
                        all_locator_text = source.get("producer_source_definition_zh", "") + "；" + source.get("counter_review_entry_zh", "") + "；" + source.get("counter_review_qualification_zh", "")
                    fact_text = app or fact
                    if batch == "religion" and key == "R11" and item_id != "NOM-003222":
                        fact_text = fact
                    if batch == "religion" and key == "R08" and "deerpark.app" in variant["url"]:
                        fact_text = fact
                    if batch == "religion" and key == "R20":
                        fact_text = fact
                    if batch == "religion" and key in {"R26", "R27", "R29", "R34"}:
                        fact_text = fact
                    local_c = one_line(c_row(row, batch))
                    delta_values = row.get("adjudication_delta", row.get("a_overlay_differences", []))
                    if isinstance(delta_values, str):
                        delta_values = [delta_values]
                    delta_values = [str(x) for x in delta_values]
                    source_limit = str(source.get("narrow_sense_and_limits", source.get("counter_review_qualification_zh", "")))
                    original_date_record = source.get("access_date", source.get("access_dates_as_recorded", []))
                    claim_notes = [
                        f"原地图={chain['map_path']}；原映射键={key}；原输入={item_id}",
                        f"锁定C成员行={local_c}",
                        f"原源日期记录={one_line(original_date_record)}；本claim accessed_at沿source registry记录={registry['accessed_at']}",
                        f"来源资格/限制={one_line(source_limit)}",
                    ]
                    if app:
                        claim_notes.append("A/C逐项采用语义=" + one_line(app))
                    if delta_values:
                        claim_notes.append("锁定机械图记录的A差分摘要=" + one_line("；".join(delta_values)))
                    if all_locator_text:
                        claim_notes.append("锁定来源记录=" + one_line(all_locator_text))
                    if batch == "religion" and key == "R08" and "deerpark.app" in variant["url"]:
                        claim_notes.append("该网页是第三方CBETA文本转录阅读页，不标CBETA官方版本；沿cosmology-components A的既有资格。")
                    if batch == "religion" and key == "R20" and "liberal.ntu.edu.tw" in variant["url"]:
                        claim_notes.append("沿旧A资格，访问日按当前C明确记录的2026-10-03，不称本轮重读或校本。")
                    if batch == "religion" and key == "R34":
                        claim_notes.append("本C直接核原始XML；撤P关于旧A已审的误述。")
                    if batch == "religion" and key == "R11" and item_id == "NOM-001684":
                        claim_notes.append("该项另以独立既裁S03 overlay附接：只保《抱朴子·金丹》卷四外丹反复转炼词族背景；不作内丹或火劫程序。")
                    lineage = lineage_for(batch, key, registry["title"], fact_text, app, variant["url"])
                    claim_rows.append({
                        "claim_id": claim_id,
                        "item_id": item_id,
                        "claim_type": claim_type_for(variant["url"], registry["title"], registry["source_kind"]),
                        "lineage": lineage,
                        "claim_text": one_line(fact_text),
                        "source_id": source_id,
                        "locator": variant["url"] + ("；" + one_line(all_locator_text) if all_locator_text else ""),
                        "evidence_excerpt_or_fact": one_line(all_locator_text or fact),
                        "accessed_at": registry["accessed_at"],
                        "evidence_receipt_id": "",
                        "status": "supported",
                        "notes": one_line("；".join(claim_notes)),
                    })
                    item_claims.append(claim_id)
                    item_source_ids.add(source_id)
            if batch == "religion" and item_id == "NOM-001684":
                # Carry the independently adjudicated, unkeyed S03 overlay as
                # its own sourced claim. Never invent an R-key for this source.
                overlay_url = "https://zh.wikisource.org/w/index.php?oldid=2401928&title=%E6%8A%B1%E6%9C%B4%E5%AD%90%2F%E5%8D%B704"
                overlay_uid = ("religion", "S03-overlay", overlay_url)
                if overlay_uid not in source_refs:
                    raise RuntimeError("S03 source registry row is missing")
                overlay_source_id = source_refs[overlay_uid]
                overlay_source = source_row_by_id[overlay_source_id]
                overlay_claim_id = f"ZHOR-{claim_num:06d}"
                claim_num += 1
                if claim_num - 1 > L499B_CLAIM_END:
                    raise RuntimeError("L499B claim reservation exhausted")
                overlay_fact = "既裁S03仅支持《抱朴子·金丹》卷四外丹语境中‘九转’反复转炼的中文构件背景；不指内丹程序，也不是小说火劫出处。"
                overlay_notes = (
                    "本claim承接独立锁定的cosmology-components A之S03 overlay，并由本批宗教C/A逐项限定；"
                    "来源不在本批R/C索引，故不铸造source_key；来源身份、日期和资格沿既裁记录，不称本轮重新核页。"
                )
                claim_rows.append({
                    "claim_id": overlay_claim_id,
                    "item_id": item_id,
                    "claim_type": "historical-sense",
                    "lineage": "alchemy",
                    "claim_text": one_line(overlay_fact),
                    "source_id": overlay_source_id,
                    "locator": overlay_url,
                    "evidence_excerpt_or_fact": one_line(overlay_fact),
                    "accessed_at": overlay_source["accessed_at"],
                    "evidence_receipt_id": "",
                    "status": "supported",
                    "notes": one_line(overlay_notes + "；本组另附cosmology-components A及本批完整P/C/A锁链。"),
                })
                item_claims.append(overlay_claim_id)
                item_source_ids.add(overlay_source_id)
            claim_ids_by_item[item_id] = sorted(item_claims)
            source_ids_by_item[item_id] = sorted(item_source_ids)

            disposition_value = disposition(row, batch)
            mode = "reuse" if item_claims else "no-additional-external"
            c_ref = chain["counter_review"]["artifact"]
            a_ref = chain["adjudication"]["artifact"]
            p_ref = chain["producer"]["artifact"]
            evidence = [p_ref, c_ref, a_ref]
            attachment_refs: list[dict[str, str]] = []
            if batch == "religion" and item_id == "NOM-001684":
                require_hash(ROOT / COSMOLOGY_A["path"], COSMOLOGY_A["sha256"])
                evidence.append(COSMOLOGY_A)
                attachment_refs.append({"artifact": COSMOLOGY_A, "locked_by": c_ref})
            if batch == "religion" and item_id == "NOM-000299":
                require_hash(ROOT / COSMOLOGY_A["path"], COSMOLOGY_A["sha256"])
                require_hash(ROOT / COSMOLOGY_C["path"], COSMOLOGY_C["sha256"])
                evidence.append(COSMOLOGY_A)
                attachment_refs.append({"artifact": COSMOLOGY_A, "locked_by": c_ref})
                evidence.append(COSMOLOGY_C)
                attachment_refs.append({"artifact": COSMOLOGY_C, "locked_by": COSMOLOGY_A})
            if any(ref_item["path"] == COSMOLOGY_A["path"] for ref_item in evidence):
                pass
            delta_values = row.get("adjudication_delta", row.get("a_overlay_differences", []))
            if isinstance(delta_values, str):
                delta_values = [delta_values]
            delta_values = [str(x) for x in delta_values]
            c_scope = exact_line_scope(c_text, c_row(row, batch), c_ref)
            current_notes = one_line(owner.get("notes", ""))
            c_text_row = one_line(c_row(row, batch))
            a_delta_text = "锁定机械图记录的差分摘要：" + "；".join(delta_values) if delta_values else "无逐项差分；采用A对整批的明确裁定。"
            original_keys = source_keys(row)
            chosen, withdrawn, contrast = selected_by_item[item_id]
            original_claim_ids = row.get("withdrawn_claim_ids", row.get("withdrawn_old_claim_ids", row.get("retract_old_claim_ids", [])))
            rationale_parts = [
                f"逐项按锁定A>C>P裁定{item_id}；C行={c_text_row}",
                f"原source_keys={','.join(original_keys) or '无'}；A/C明示撤源={','.join(withdrawn) or '无'}",
                f"保留为正向/限用claim的source keys={','.join(chosen) or '无'}；仅作反例/辨义的source keys={','.join(contrast) or '无'}",
                f"旧claim撤回提示={','.join(str(x) for x in original_claim_ids) or '无'}；不复用旧claim ID",
                f"本图所录A差分={a_delta_text}",
            ]
            if not item_claims:
                rationale_parts.append("本组无正向外源claim：按C/A的撤挂、不增或纯辨义处置保留边界；不宣称穷尽查无源。")
            local_interp = "当前items.notes（原样）=" + current_notes + "；当前锁定C成员行（原样）=" + c_text_row
            if delta_values:
                local_interp += "；本图所录A差分=" + one_line("；".join(delta_values))
            limits_parts = ["锁定C成员行（原样）=" + c_text_row]
            if delta_values:
                limits_parts.append("锁定图所录A差分摘要=" + one_line("；".join(delta_values)))
            limits_parts.append("保留原声源、条件、当地义界与不确定性；不由来源改写姓名结构、kind、同指或书内因果。")
            if contrast:
                limits_parts.append("辨义/反例来源只作边界记录，不登记成该输入的正向外源结论。")
            group: dict[str, Any] = {
                "group_id": f"M2-SCREEN-L499B-{global_group_index:04d}",
                "input_ids": [f"item:{item_id}"],
                "mode": mode,
                "item_ids": [item_id],
                "required_claim_ids": sorted(item_claims),
                "rationale": one_line("；".join(rationale_parts)),
                "in_book_interpretation": one_line(local_interp),
                "limits": one_line("；".join(limits_parts)),
                "evidence": evidence,
                "local_anchors": [anchor_lock],
                "destination": None,
                "later_translation_guidance": "仅把经A/C裁定的中文外部词义、词族背景和限制交给后续M3；本片段不生成英文候选。",
            }
            if item_claims:
                member = {
                    "item_id": item_id,
                    "claim_ids": sorted(item_claims),
                    "source_ids": sorted(item_source_ids),
                    "name_analysis_ids": [],
                    "local_anchors": [anchor_lock],
                    "adjudication_excerpt": chain["a_excerpt"],
                    "projection_sha256": "",
                    "input_ids": [f"item:{item_id}"],
                    "external_claims": [],
                    "reviewed_scope": c_scope,
                }
                inherited: dict[str, Any] = {
                    "schema_version": 2,
                    "producer": {"task_id": chain["producer"]["task_id"], "artifact": p_ref},
                    "counter_review": {
                        "task_id": chain["counter_review"]["task_id"],
                        "artifact": c_ref,
                        "locks_producer_sha256": p_ref["sha256"],
                    },
                    "adjudication": {
                        "task_id": chain["adjudication"]["task_id"],
                        "artifact": a_ref,
                        "locks_counter_review_sha256": c_ref["sha256"],
                        "disposition": "adopted-with-limits",
                        "disposition_excerpt": chain["a_excerpt"],
                    },
                    "members": [member],
                }
                if attachment_refs:
                    inherited["attachments"] = attachment_refs
                group["inherited_chain"] = inherited
                member["projection_sha256"] = pipeline.canonical_payload_sha256(
                    pipeline._m2_external_inherited_member_projection(
                        group,
                        member,
                        tables={"chinese-origins": claim_rows, "name-analysis": []},
                        source_metadata={row["source_id"]: row for row in source_registry},
                    )
                )
            groups.append(group)
            active_ids_by_item[item_id] = disposition_value
            global_group_index += 1
    return claim_rows, groups, claim_ids_by_item, source_ids_by_item, contrast_by_item, active_ids_by_item


def validate_outputs(
    pipeline: Any,
    groups: list[dict[str, Any]],
    claims: list[dict[str, str]],
    sources: list[dict[str, str]],
    input_item_ids: list[str],
    current_items_all: dict[str, dict[str, str]],
    context_anchors: dict[str, str],
    current_forms: list[dict[str, str]],
) -> dict[str, Any]:
    owners = {item_id: current_items_all[item_id] for item_id in input_item_ids}
    full_census = pipeline.m2_external_input_census(owners)
    scoped_keys = [f"item:{item_id}" for item_id in input_item_ids]
    missing = [key for key in scoped_keys if key not in full_census]
    if missing:
        raise RuntimeError(f"fragment input absent from fixed M2 census: {missing[:10]}")
    scoped_census = {key: full_census[key] for key in scoped_keys}
    claim_table = {"chinese-origins": claims, "name-analysis": [], "forms": current_forms, "dossiers": []}
    source_meta = {row["source_id"]: row for row in sources}
    receipts_report = pipeline.validate_task_receipts()
    if not receipts_report.get("valid"):
        raise RuntimeError("task receipt registry failed validation: " + " | ".join(receipts_report.get("errors", [])[:8]))
    receipts = receipts_report
    item_owner_scope = owners
    nested_members = 0
    for group in groups:
        if "inherited_chain" not in group:
            continue
        members, errors = pipeline._validate_m2_external_inherited_chain(
            group,
            item_owners=item_owner_scope,
            tables=claim_table,
            source_metadata=source_meta,
            evidence_refs={(ref["path"], ref["sha256"]) for ref in group["evidence"]},
            group_anchors={entry["anchor"]: entry["sha256"] for entry in group["local_anchors"]},
            input_anchors={},
            receipts=receipts,
        )
        if errors:
            raise RuntimeError("standard inherited-chain validation failed for " + group["group_id"] + ": " + " | ".join(errors[:8]))
        nested_members += len(members)
    screening = {
        "schema_version": 2,
        "source_critical_sha256": sha256_file(CRITICAL_PATH),
        "input_locks": list(pipeline.M2_EXTERNAL_INPUT_LOCKS),
        "tp_source_migration": {
            "from_critical_sha256": pipeline.M2_EXTERNAL_TP_CRITICAL,
            "to_critical_sha256": sha256_file(CRITICAL_PATH),
            "rationale": "沿construction现行AF047至D758迁移；本片段只绑定当前219个输入的D758局部锚，不重做TP。",
            "evidence": [{"path": "build/zh-critical.txt", "sha256": sha256_file(CRITICAL_PATH)}],
        },
        "prior_snapshot": None,
        "dispositions": groups,
        "notes": "L499B拆分批219输入局部片段；不能解释为全池覆盖、全池accepted或M2正式接受。",
    }
    with tempfile.TemporaryDirectory(prefix="l499b-validation-", dir=JOB) as tmp:
        tmpdir = Path(tmp)
        screening_path = tmpdir / "screening.json"
        source_path = tmpdir / "all-sources.tsv"
        screening_path.write_text(json.dumps(screening, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        existing_header, existing_rows = read_tsv(ROOT / "data/research/sources.tsv")
        if tuple(existing_header) != tuple(pipeline.RESEARCH_SOURCE_HEADER):
            raise RuntimeError("current research source registry header drift")
        by_id = {row["source_id"]: row for row in existing_rows}
        for row in sources:
            if row["source_id"] in by_id:
                raise RuntimeError(f"new source id collides with current registry: {row['source_id']}")
            by_id[row["source_id"]] = row
        write_tsv(source_path, pipeline.RESEARCH_SOURCE_HEADER, list(by_id.values()))
        manifest = {
            "source_critical_sha256": screening["source_critical_sha256"],
            "screening_evidence": {"path": screening_path.relative_to(ROOT).as_posix(), "sha256": sha256_file(screening_path)},
        }
        original_census = pipeline.m2_external_input_census
        pipeline.m2_external_input_census = lambda _owners: scoped_census
        try:
            report = pipeline.validate_m2_external_screening(
                manifest,
                screening["source_critical_sha256"],
                item_owners=owners,
                tables=claim_table,
                context_anchors=context_anchors,
                research_sources_path=source_path,
                receipts=receipts,
            )
        finally:
            pipeline.m2_external_input_census = original_census
    if not report.get("valid") or not report.get("complete"):
        raise RuntimeError("standard 219-input scoped M2 validator rejected the fragment: " + " | ".join(report.get("errors", [])[:12]))
    if report.get("input_total") != 219 or report.get("disposed_inputs") != 219:
        raise RuntimeError(f"local census is not exactly 219 inputs: {report.get('input_total')}/{report.get('disposed_inputs')}")
    if nested_members != sum("inherited_chain" in group for group in groups):
        raise RuntimeError("inherited member count differs from positive-claim groups")
    return {
        "valid": True,
        "complete": True,
        "input_total": report["input_total"],
        "disposed_inputs": report["disposed_inputs"],
        "inherited_groups": len(report["inherited_group_ids"]),
        "inherited_members": nested_members,
        "claim_count": len(claims),
        "source_count": len(sources),
        "input_census_sha256": report["input_census_sha256"],
        "pipeline_sha256": sha256_file(PIPELINE_PATH),
        "critical_sha256": sha256_file(CRITICAL_PATH),
        "receipt_registry_count": receipts_report["receipt_count"],
        "scope_note": "This is only the injected 219-input local fixture; omitted M2 inputs and PROJECT acceptance were not validated here.",
    }


def main() -> None:
    require_hash(PIPELINE_PATH, TASK_PIPELINE_SHA256)
    require_hash(ITEMS_PATH, TASK_ITEMS_SHA256)
    require_hash(FORMS_PATH, TASK_FORMS_SHA256)
    require_hash(CRITICAL_PATH, TASK_CRITICAL_SHA256)
    pipeline = load_pipeline()
    maps: dict[str, dict[str, Any]] = {}
    source_maps: dict[str, dict[str, dict[str, Any]]] = {}
    rows_by_batch: dict[str, list[dict[str, Any]]] = {}
    chain_by_batch: dict[str, dict[str, Any]] = {}
    current_pipeline_receipts = pipeline.validate_task_receipts()
    if not current_pipeline_receipts.get("valid"):
        raise RuntimeError("task receipt registry invalid before mapping")
    for batch_config in MAPS:
        map_path = ROOT / batch_config["path"]
        require_hash(map_path, batch_config["sha256"])
        doc = read_json(map_path)
        batch = batch_config["name"]
        if len(doc.get("inputs", [])) != {"titles": 74, "social": 83, "religion": 62}[batch]:
            raise RuntimeError(f"locked {batch} map input count drift")
        if batch == "religion" and doc.get("acceptance") != "not_accepted; mechanical projection only":
            raise RuntimeError("religion map status changed")
        maps[batch] = doc
        source_maps[batch] = map_sources(doc, batch)
        rows_by_batch[batch] = doc["inputs"]
        c_ref = doc["locks"]["C"]
        a_ref = doc["locks"]["A"]
        require_hash(ROOT / c_ref["path"], c_ref["sha256"])
        require_hash(ROOT / a_ref["path"], a_ref["sha256"])
        c_text = (ROOT / c_ref["path"]).read_text(encoding="utf-8")
        a_text = (ROOT / a_ref["path"]).read_text(encoding="utf-8")
        p_ref = batch_config["p"]
        require_hash(ROOT / p_ref["path"], p_ref["sha256"])
        if p_ref["task_id"] not in c_text or batch_config["c_task"] not in a_text or batch_config["a_task"] not in a_text:
            raise RuntimeError(f"locked {batch} P/C/A task identities do not match source documents")
        if batch_config["a_excerpt"] not in a_text:
            raise RuntimeError(f"A adoption excerpt missing for {batch}")
        # Preserve the original, locked P/C/A identities. The shared pipeline
        # validator rejects any conflicting registered receipt but permits an
        # absent historical registration; do not fabricate receipts here.
        for role, artifact in (("producer", p_ref), ("counter-reviewer", c_ref), ("adjudicator", a_ref)):
            matches = [r for r in current_pipeline_receipts["by_id"].values() if r.get("output_path") == artifact["path"] or r.get("output_sha256") == artifact["sha256"]]
            if len(matches) > 1:
                raise RuntimeError(f"{batch} {role} has ambiguous registered artifact receipts")
            if matches:
                receipt = matches[0]
                task_id = p_ref["task_id"] if role == "producer" else (batch_config["c_task"] if role == "counter-reviewer" else batch_config["a_task"])
                expected_role = "counter-reviewer" if role == "counter-reviewer" else ("adjudicator" if role == "adjudicator" else "producer")
                expected_status = "accepted" if role == "adjudicator" else "completed"
                predecessor = p_ref["sha256"] if role == "counter-reviewer" else (c_ref["sha256"] if role == "adjudicator" else None)
                if (receipt.get("task_id") != task_id or receipt.get("stage") != "M2"
                        or receipt.get("role") != expected_role or receipt.get("status") != expected_status
                        or receipt.get("output_path") != artifact["path"]
                        or receipt.get("output_sha256") != artifact["sha256"]
                        or (predecessor and receipt.get("input_sha256") != predecessor)):
                    raise RuntimeError(f"{batch} {role} has a conflicting registered receipt: {receipt}")
        chain_by_batch[batch] = {
            "name": batch,
            "map_path": batch_config["path"],
            "producer": {"task_id": p_ref["task_id"], "artifact": ref(p_ref["path"], p_ref["sha256"])},
            "counter_review": {"task_id": batch_config["c_task"], "artifact": ref(c_ref["path"], c_ref["sha256"])},
            "adjudication": {"task_id": batch_config["a_task"], "artifact": ref(a_ref["path"], a_ref["sha256"])},
            "a_excerpt": batch_config["a_excerpt"],
        }

    all_inputs: list[tuple[str, dict[str, Any]]] = [(batch, row) for batch in ("titles", "social", "religion") for row in rows_by_batch[batch]]
    ids = [input_id(row, batch) for batch, row in all_inputs]
    if len(ids) != 219 or len(set(ids)) != 219:
        raise RuntimeError(f"the three maps do not form 219 unique inputs: {len(ids)}/{len(set(ids))}")
    current_headers, current_item_rows = read_tsv(ITEMS_PATH)
    current_items_all = {row["item_id"]: row for row in current_item_rows}
    missing = sorted(set(ids) - set(current_items_all))
    if missing:
        raise RuntimeError(f"fixed input IDs absent from current items.tsv: {missing[:10]}")
    _, current_forms = read_tsv(FORMS_PATH)
    context_anchors = make_context_anchors(ROOT)

    selected_by_item: dict[str, tuple[list[str], list[str], list[str]]] = {}
    selected_tuple: dict[str, list[tuple[str, list[str], list[str]]]] = {}
    for batch, row in all_inputs:
        item_id = input_id(row, batch)
        chosen, withdrawn, contrast = selected_keys(row, batch, source_maps[batch], item_id)
        # Whole disposition classes that do not adopt external lexical claims
        # are closed without fabricated claims, even where a source key remains
        # as a bounded counterexample.
        if batch == "religion" and disposition(row, batch) in {"辨义", "撤挂", "不增"}:
            contrast = sorted(set(contrast) | set(chosen))
            chosen = []
        selected_by_item[item_id] = (chosen, withdrawn, contrast)
        selected_tuple[item_id] = [(key, withdrawn, contrast) for key in chosen]

    source_rows, source_refs, source_metadata = build_source_registry(rows_by_batch, source_maps, selected_by_item)
    claims, groups, claims_by_item, source_ids_by_item, contrast_by_item, disposition_by_item = build_claims_and_groups(
        pipeline,
        rows_by_batch,
        source_maps,
        maps,
        chain_by_batch,
        source_rows,
        source_refs,
        source_metadata,
        current_items_all,
        context_anchors,
        selected_by_item,
    )

    # The one source-map gap explicitly carried by this batch is restored from
    # its locked independent A. It is not guessed into the R-key index.
    overlay_source_id = next((row["source_id"] for row in source_rows if "unkeyed support" in row["notes"] and "S03" in row["notes"]), None)
    if not overlay_source_id or not any(row["item_id"] == "NOM-001684" and row["source_id"] == overlay_source_id for row in claims):
        raise RuntimeError("required S03 outer-alchemy overlay is missing from the 219 payload")
    for input_key, row in zip([f"item:{x}" for x in ids], groups, strict=True):
        if row["input_ids"] != [input_key]:
            raise RuntimeError("group order/input attachment drift")
    if len(claims) == 0 or len(source_rows) == 0:
        raise RuntimeError("payload unexpectedly has no adopted source claims")
    if len({row["claim_id"] for row in claims}) != len(claims):
        raise RuntimeError("duplicate claim IDs")
    if len({row["source_id"] for row in source_rows}) != len(source_rows):
        raise RuntimeError("duplicate source IDs")
    claim_numbers = [int(row["claim_id"].split("-")[1]) for row in claims]
    if min(claim_numbers) < L499B_CLAIM_START or max(claim_numbers) > L499B_CLAIM_END:
        raise RuntimeError("claim IDs escape reserved L499B allocation")
    for item_id in ids:
        row_disposition = disposition_by_item[item_id]
        is_positive = ("限保" in row_disposition or "限用" in row_disposition) and bool(selected_by_item[item_id][0])
        if is_positive and not claims_by_item[item_id]:
            raise RuntimeError(f"positive limited disposition has no qualifying adopted claim: {item_id}")

    origin_header = tuple(pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"])
    write_tsv(OUT / "chinese-origins.tsv", origin_header, claims)
    write_tsv(OUT / "sources.tsv", pipeline.RESEARCH_SOURCE_HEADER, source_rows)
    fragment = {
        "schema_version": 2,
        "source_critical_sha256": sha256_file(CRITICAL_PATH),
        "input_locks": list(pipeline.M2_EXTERNAL_INPUT_LOCKS),
        "tp_source_migration": {
            "from_critical_sha256": pipeline.M2_EXTERNAL_TP_CRITICAL,
            "to_critical_sha256": sha256_file(CRITICAL_PATH),
            "rationale": "沿construction现行AF047至D758迁移；本片段只绑定当前219个输入的D758局部锚，不重做TP。",
            "evidence": [{"path": "build/zh-critical.txt", "sha256": sha256_file(CRITICAL_PATH)}],
        },
        "prior_snapshot": None,
        "dispositions": groups,
        "notes": "L499B拆分批219输入局部片段；不是全池覆盖、不是全池accepted，也不是M2正式接受。",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "input-dispositions.fragment.json").write_text(json.dumps(fragment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    validation = validate_outputs(pipeline, groups, claims, source_rows, ids, current_items_all, context_anchors, current_forms)
    validation["map_inputs"] = {batch: len(rows_by_batch[batch]) for batch in rows_by_batch}
    validation["groups"] = len(groups)
    validation["positive_claim_inputs"] = sum(bool(claims_by_item.get(item_id)) for item_id in ids)
    validation["contrast_only_or_no_claim_inputs"] = sum(not claims_by_item.get(item_id) for item_id in ids)
    validation["claim_id_range"] = [min(claim_numbers), max(claim_numbers)]
    validation["source_id_range"] = [source_rows[0]["source_id"], source_rows[-1]["source_id"]]
    validation["withdrawn_source_key_count"] = sum(bool(selected_by_item[item_id][1]) for item_id in ids)
    validation["contrast_source_key_count"] = sum(len(contrast_by_item.get(item_id, [])) for item_id in ids)
    registered_source_chain_artifacts = []
    unregistered_source_chain_artifacts = []
    for batch, chain in chain_by_batch.items():
        for role in ("producer", "counter_review", "adjudication"):
            artifact = chain[role]["artifact"]
            exact = [receipt["receipt_id"] for receipt in current_pipeline_receipts["by_id"].values()
                     if receipt.get("output_path") == artifact["path"] and receipt.get("output_sha256") == artifact["sha256"]]
            record = {"batch": batch, "role": role, "path": artifact["path"], "sha256": artifact["sha256"]}
            if exact:
                record["receipt_ids"] = exact
                registered_source_chain_artifacts.append(record)
            else:
                unregistered_source_chain_artifacts.append(record)
    validation["source_chain_receipt_match_count"] = len(registered_source_chain_artifacts)
    validation["source_chain_receipt_matches"] = registered_source_chain_artifacts
    validation["unregistered_source_chain_artifacts"] = unregistered_source_chain_artifacts
    validation["receipt_note"] = "The current 2283-row receipt registry validates. No source-chain receipt is fabricated; the standard scoped validator checks locked P/C/A artifacts and task identities, rejecting any conflicting registered receipt."
    (JOB / "validation-report.json").write_text(json.dumps(validation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(validation, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
