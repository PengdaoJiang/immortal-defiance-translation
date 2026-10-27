#!/usr/bin/env python3
"""Rebuild the L499A 280-input M2 attachment fragment."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import tempfile
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
OUT = JOB / "payload"
ITEMS = ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature/items.tsv"
FORMS = ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature/forms.tsv"
SOURCES = ROOT / "data/research/sources.tsv"
ORIGINS = ROOT / "data/nomenclature/chinese-origins.tsv"
CRITICAL = ROOT / "build/zh-critical.txt"

LOCKS = {
    "data/nomenclature/discovery/r1-20261004-beast81.mechanical-map.json": "3F7D4DDE8FDE9AEC267E60D74F04AD92D6B8443E037C59EAEC5B7DBDEE69B79F",
    "data/nomenclature/discovery/r1-20261004-stars35.mechanical-map.json": "86BCB7388F0FADC1DEA878EC3FDF5310F611D35EE030894347CACEE5097735FA",
    "data/nomenclature/discovery/r1-20261004-late-soul74.mechanical-map.json": "CBF12B31F06554057D146A4ACC46E846D887C2E22F2FDFDCCC7452092FAB9814",
    "data/nomenclature/discovery/r1-20261004-late-cult90.mechanical-map.json": "C62B9DDF93511222470478D5C02B1DF08E6B246CCBE23CD4530DBB6A92E4E903",
    "data/nomenclature/discovery/r1-20261004-stars35.mapping-overlay.json": "DC9A63654DCFD8BADFC374FB0095F4424C13D6921CF27405475386C9C37C4355",
    "build/staging/m2-external-20261004-current-candidate/nomenclature/items.tsv": "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF",
    "build/staging/m2-external-20261004-current-candidate/nomenclature/forms.tsv": "4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04",
    "build/zh-critical.txt": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
}
MAPS = [
    ("BEAST81", "data/nomenclature/discovery/r1-20261004-beast81.mechanical-map.json", 81,
     "01a10335-879d-7323-892a-c7860698f01e", "01a10350-98b3-7423-afd4-01c092bf5210", "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"),
    ("STARS35", "data/nomenclature/discovery/r1-20261004-stars35.mechanical-map.json", 35,
     "01a10335-879d-70c0-8080-1534a57bd2ff", "01a10355-73d0-7d42-a430-219e7be982e9", "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"),
    ("SOUL74", "data/nomenclature/discovery/r1-20261004-late-soul74.mechanical-map.json", 74,
     "01a1031c-e0e9-7ef1-a072-52be1b20c17f", "01a10342-3b78-77a3-8b26-17564c25bb3b", "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"),
    ("CULT90", "data/nomenclature/discovery/r1-20261004-late-cult90.mechanical-map.json", 90,
     "01a1031c-e0bc-7e33-851d-704137d71323", "01a10342-3b77-7672-adc3-e3f80b7c64ee", "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"),
]
CLAIM_FIRST, CLAIM_LAST = 11252, 12751
CLAIM_PREFIX, SOURCE_PREFIX, GROUP_PREFIX = "ZHOR-", "SRC-M2-L499A-", "M2-SCREEN-L499A-"
CONSIDERED_ONLY = {("CULT90", "NOM-003144"): {"CD"}}
A_WITHDRAWN_SOURCE_KEYS = {
    ("SOUL74", "NOM-002240"): {"H"},
    ("SOUL74", "NOM-002662"): {"Y"},
    ("SOUL74", "NOM-002800"): {"Y"},
    ("SOUL74", "NOM-002813"): {"S4", "S5"},
    ("SOUL74", "NOM-002962"): {"Y"},
    ("SOUL74", "NOM-002993"): {"S"},
    ("SOUL74", "NOM-003101"): {"Y"},
}
COMPARISONS = {
    ("BEAST81", "NOM-000239"): {"C-栾", "C-欒"},
    ("BEAST81", "NOM-002708"): {"C-栾", "C-欒"},
    ("BEAST81", "NOM-002929"): {"C-栾", "C-欒"},
    ("BEAST81", "NOM-002468"): {"EXT-TIAN-NIU"},
    ("BEAST81", "NOM-003066"): {"EXT-TIAN-NIU"},
    ("BEAST81", "NOM-003127"): {"EXT-TIAN-NIU"},
    ("BEAST81", "NOM-003131"): {"FB-C01", "FB-C06"},
    ("BEAST81", "NOM-003227"): {"FB-C13"},
    ("BEAST81", "NOM-002709"): {"C-火鸟"},
    ("STARS35", "NOM-002506"): {"S23"},
    ("STARS35", "NOM-002625"): {"S18", "S19", "C25"},
    ("STARS35", "NOM-002946"): {"S22"},
    ("STARS35", "NOM-003143"): {"C24"},
    ("STARS35", "NOM-003224"): {"S17"},
    ("SOUL74", "NOM-002707"): {"S34"},
    ("SOUL74", "NOM-003005"): {"Y"},
    ("SOUL74", "NOM-003101"): {"Q1", "Q2"},
    ("CULT90", "NOM-002695"): {"X"},
    ("CULT90", "NOM-003094"): {"N"},
}

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()

def file_sha(path: Path) -> str:
    return sha(path.read_bytes())

def ref(path: str) -> dict[str, str]:
    return {"path": path, "sha256": file_sha(ROOT / path)}

def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))

def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if not reader.fieldnames:
            raise RuntimeError(f"missing TSV header: {path}")
        return list(reader.fieldnames), list(reader)

def write_tsv(path: Path, header: tuple[str, ...] | list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(header), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

def clean(value: Any) -> str:
    return str(value or "").replace("\r", " ").replace("\n", " ").replace("\t", " ").strip()

def iid(row: dict[str, Any]) -> str:
    return str(row.get("id") or row.get("nom_id") or "")

def row_keys(row: dict[str, Any], name: str) -> list[str]:
    value = row.get(name, [])
    if not isinstance(value, list):
        raise RuntimeError(f"{iid(row)} {name} is not an array")
    return [str(x) for x in value]

def withdrawn_keys(tag: str, row: dict[str, Any]) -> list[str]:
    item=iid(row)
    adopted=set(row_keys(row,"source_keys"))
    result=row_keys(row,"withdrawn_source_keys")+row_keys(row,"rejected_source_keys")
    result+=sorted(A_WITHDRAWN_SOURCE_KEYS.get((tag,item),set()))
    revoked=row.get("revoked_claims",[])
    if not isinstance(revoked,list):
        raise RuntimeError(f"{tag}/{item} revoked_claims is not an array")
    for old in revoked:
        if not isinstance(old,dict):
            raise RuntimeError(f"{tag}/{item} revoked_claims entry is not an object")
        key=old.get("source_key")
        # Keep a key-level withdrawal distinct from a withdrawn claim made
        # from a source that remains selected for a narrower supported fact.
        if key and key not in adopted:
            result.append(str(key))
    result=list(dict.fromkeys(result))
    overlap=adopted.intersection(result)
    if overlap:
        raise RuntimeError(f"{tag}/{item} source key is both adopted and wholly withdrawn: {sorted(overlap)}")
    return result

def legacy_claim_withdrawals(row: dict[str, Any]) -> list[str]:
    result=[]
    for field in ("withdrawn_claim_ids","withdrawn_old_claim_numbers"):
        value=row.get(field,[])
        if not isinstance(value,list):
            raise RuntimeError(f"{iid(row)} {field} is not an array")
        result.extend(str(x) for x in value)
    return list(dict.fromkeys(result))

def c_disposition(row: dict[str, Any]) -> str:
    return str(row.get("c_disposition_original") or row.get("c_disposition") or "")

def a_delta(row: dict[str, Any]) -> str:
    for name in ("a_explicit_coverage_difference", "a_delta", "a_overrides", "a_explicit_delta"):
        value = row.get(name)
        if isinstance(value, list):
            return "；".join(str(x) for x in value if x)
        if value:
            return str(value)
    return ""

def source_fact(source: dict[str, Any]) -> str:
    for key in ("reviewed_narrow_claim", "narrow_claim", "narrow_meaning", "narrow_sense", "fact", "claim"):
        value = source.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""

def source_ref_claimable(tag: str, key: str, source_ref: dict[str, str]) -> bool:
    # SOUL74/Q2's third URL is an About page used only to establish the
    # institution behind the two substantive article views.
    return not (tag == "SOUL74" and key == "Q2" and source_ref.get("locator", "").startswith("关于页"))

def source_ref_fact(tag: str, key: str, source: dict[str, Any], source_ref: dict[str, str]) -> str:
    if tag == "CULT90" and key == "Q":
        host = (urlparse(source_ref["url"]).hostname or "").lower()
        if host in {"dict.revised.moe.edu.tw", "dict.concised.moe.edu.tw"}:
            return "教育部《吐纳》辞书词条释义1—3所列词义；用于区分炼养／呼吸相关义与一般出入、言谈义。"
        if host == "zh.daoinfo.org":
            return "道教文化中心《炼气》页所述炼气语境；只支持炼养、呼吸／导引相关词域。"
    if tag == "SOUL74" and key == "Q2" and not source_ref_claimable(tag,key,source_ref):
        return "仅核对制作主体与资料库性质；不支持NOM-003101的气论事实。"
    return source_fact(source)

def source_ref_limits(tag: str, key: str, source: dict[str, Any], source_ref: dict[str, str]) -> str:
    if tag == "SOUL74" and key == "Q2" and not source_ref_claimable(tag,key,source_ref):
        return "仅用于制作主体与资料库性质核验；不支持该页之外的气论事实、词义或NOM-003101本地解释。"
    return source_limits(source)

def source_limits(source: dict[str, Any]) -> str:
    for key in ("limits", "narrow_limit", "limit", "boundary"):
        value = source.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""

def source_refs(source: dict[str, Any]) -> list[dict[str, str]]:
    raw = source.get("references", source.get("urls", source.get("url")))
    if isinstance(raw, (str, dict)):
        raw = [raw]
    if not isinstance(raw, list):
        return []
    result = []
    for entry in raw:
        if isinstance(entry, str):
            item = {"url": entry, "locator": source.get("locator", ""),
                    "access_date": source.get("access_date", ""),
                    "qualification": source.get("qualification", source.get("source_eligibility", ""))}
        elif isinstance(entry, dict):
            item = {"url": entry.get("url", ""),
                    "locator": entry.get("locator", source.get("locator", "")),
                    "access_date": entry.get("access_date", source.get("access_date", "")),
                    "qualification": entry.get("qualification", source.get("qualification", source.get("source_eligibility", "")))}
        else:
            continue
        if item["url"]:
            result.append({k: str(v or "") for k, v in item.items()})
    locators = source.get("locators")
    if isinstance(locators, list) and len(locators) == len(result):
        for index, locator in enumerate(locators):
            if not result[index]["locator"]:
                result[index]["locator"] = str(locator)
    unique, seen = [], set()
    for item in result:
        if item["url"] not in seen:
            seen.add(item["url"])
            unique.append(item)
    return unique

def source_qual(source: dict[str, Any], source_ref: dict[str, str]) -> str:
    return str(source_ref.get("qualification") or source.get("qualification") or source.get("source_eligibility") or "")

def access_day(text: str) -> str:
    values = re.findall(r"20\d{2}-\d{2}-\d{2}", text)
    valid = []
    for value in values:
        try:
            date.fromisoformat(value)
            valid.append(value)
        except ValueError:
            pass
    return valid[-1] if valid else ""

def source_class(source: dict[str, Any], source_ref: dict[str, str]) -> tuple[str, str, str, str]:
    host = (urlparse(source_ref["url"]).hostname or "").lower()
    qualification = source_qual(source, source_ref)
    context = " ".join((str(source.get("name", "")), str(source.get("title", "")),
                        str(source_ref.get("locator", "")), qualification, source_fact(source)))
    if host in {"dict.revised.moe.edu.tw", "dict.concised.moe.edu.tw", "sutian.moe.edu.tw"}:
        return "authoritative-reference", "dictionary", "institutional", "台湾教育部辞书网页（版本按C记录）"
    if host == "zh.daoinfo.org":
        return "authoritative-reference", "institutional-reference", "institutional", "蓬瀛仙馆道教文化中心资料库"
    if "tripitaka.cbeta.org" in host or (
        host == "raw.githubusercontent.com" and "cbeta" in (source_ref["url"] + " " + context).lower()
    ):
        return "primary-source", "scripture-edition", "primary", "CBETA汉文电子佛典（版本按C记录）"
    if host == "zh.wikisource.org":
        kind = "scripture-edition" if any(t in context for t in ("道藏", "佛经", "佛典", "二十八章经")) else "classical-text"
        return "primary-source", kind, "primary", "维基文库数字转录（不推定底本或校勘资格）"
    if host == "ctext.org":
        return "primary-source", "classical-text", "primary", "中国哲学书电子化计划中文文本"
    if host == "www.shidianguji.com":
        return "primary-source", "classical-text", "primary", "识典古籍电子文本（未核版本不作推定）"
    negates_peer_review = bool(re.search(
        r"(?:不冒作|不是|并非|非|未|无|not|non[- ]?)[^，。；;,.]{0,16}(?:同行评议|peer[- ]reviewed)",
        qualification, re.IGNORECASE))
    positively_attests_peer_review = bool(re.search(
        r"(?:同行评议(?:论文|研究|期刊)|peer[- ]reviewed)", qualification, re.IGNORECASE))
    if positively_attests_peer_review and not negates_peer_review:
        return "peer-reviewed-research", "journal-article", "scholarly", str(source.get("publisher_or_owner") or qualification)
    negates_monograph = bool(re.search(
        r"(?:不冒作|不是|并非|非|未|无|not|non[- ]?)[^，。；;,.]{0,16}(?:专著|scholarly monograph)",
        qualification, re.IGNORECASE))
    if ("专著" in qualification or "scholarly monograph" in qualification.lower()) and not negates_monograph:
        return "scholarly-monograph", "monograph", "scholarly", str(source.get("publisher_or_owner") or qualification)
    return "authoritative-reference", "institutional-reference", "institutional", str(source.get("publisher_or_owner") or source.get("publisher") or source.get("owner") or source.get("name") or qualification or host)

def lineage(source: dict[str, Any], fact: str, locator: str) -> str:
    text = " ".join((fact, locator, source_qual(source, {}), source_limits(source), str(source.get("name", ""))))
    tests = [
        (("佛教", "佛经", "佛典", "六道", "轮回", "佛家"), "chinese-buddhist"),
        (("外丹", "内丹", "炼丹", "煉丹", "金丹", "丹道", "丹药"), "alchemy"),
        (("儒家", "儒学", "儒教", "孔子"), "confucian"),
        (("道教", "道家", "道士", "道门", "道門", "修仙", "修真"), "daoist-religious"),
        (("卦", "术数", "術數", "罗盘", "羅盤", "占卜"), "divination"),
        (("星宿", "北斗", "南斗", "星象", "斗魁", "斗柄", "星名"), "astronomy-calendar"),
        (("中医", "醫學", "医学", "药理", "藥理", "脏腑"), "medical"),
        (("民俗", "生肖", "传说", "傳說"), "folk"),
    ]
    for tokens, value in tests:
        if any(token in text for token in tokens):
            return value
    if (urlparse(locator).hostname or "") in {"ctext.org", "zh.wikisource.org", "www.shidianguji.com"}:
        return "classical"
    if any(token in text for token in ("易", "天地", "阴阳", "陰陽", "经典", "古籍")):
        return "classical"
    return "institutional"

def role_table(text: str) -> dict[str, tuple[str, str, str]]:
    result = {}
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [x.strip().replace(chr(96), "") for x in line.split("|")[1:-1]]
        if len(cells) >= 4 and cells[0] in {"P", "C", "A"}:
            path = cells[2]
            if not path.startswith(("data/", "build/")):
                path = "data/nomenclature/discovery/" + path
            digest = cells[3].upper() if re.fullmatch(r"[A-Fa-f0-9]{64}", cells[3]) else ""
            result[cells[0]] = (cells[1], path, digest)
    return result

def load_chain(tag: str, map_doc: dict[str, Any], config: tuple) -> dict[str, Any]:
    _, map_path, _, p_id, c_id, a_id = config
    if tag == "BEAST81":
        c_lock, a_lock = map_doc["locks"]["counter_review"], map_doc["locks"]["adjudication"]
        a_text = (ROOT / a_lock["path"]).read_text(encoding="utf-8")
        roles = role_table(a_text)
        if not {"P", "C", "A"} <= set(roles):
            raise RuntimeError("beast adjudication lacks exact P/C/A table")
        ptask, ppath, psha = roles["P"]
        ctask, cpath, csha = roles["C"]
        atask, _, _ = roles["A"]
        apath, asha = a_lock["path"], a_lock["sha256"]
        if (cpath, csha) != (c_lock["path"], c_lock["sha256"]) or (apath, asha) != (a_lock["path"], a_lock["sha256"]):
            raise RuntimeError("beast A table differs from locked C/A refs")
        raw = {"P": (ptask, ppath, psha), "C": (ctask, cpath, csha), "A": (atask, apath, asha)}
    elif tag == "STARS35":
        locks = map_doc["locks"]
        raw = {
            "P": (p_id, locks["producer"]["file"], locks["producer"]["sha256"]),
            "C": (c_id, locks["counter_review"]["file"], locks["counter_review"]["sha256"]),
            "A": (a_id, locks["adjudication"]["file"], locks["adjudication"]["sha256"]),
        }
        if any(locks[k]["task_id"] != raw[role][0] for role, k in (("P","producer"),("C","counter_review"),("A","adjudication"))):
            raise RuntimeError("stars task identities differ from locked map")
    elif tag == "SOUL74":
        locks = map_doc["locks"]
        raw = {
            "P": (p_id, locks["producer"]["path"], locks["producer"]["sha256"]),
            "C": (c_id, locks["counter_review"]["path"], locks["counter_review"]["sha256"]),
            "A": (a_id, locks["adjudication"]["path"], locks["adjudication"]["sha256"]),
        }
    else:
        locks = map_doc["locks"]
        raw = {role: (locks[role]["task_id"], locks[role]["path"], locks[role]["sha256"])
               for role in ("P","C","A")}
    expected = {"P": p_id, "C": c_id, "A": a_id}
    chain = {}
    for role in ("P", "C", "A"):
        task, path, digest = raw[role]
        if task != expected[role]:
            raise RuntimeError(f"{tag} {role} identity differs from locked source")
        artifact = ROOT / path
        if file_sha(artifact) != digest:
            raise RuntimeError(f"{tag} {role} hash mismatch: {path}")
        chain[role] = {"task_id": task, "path": path, "sha256": digest,
                       "text": artifact.read_text(encoding="utf-8"),
                       "ref": {"path": path, "sha256": digest}}
    p, c, a = chain["P"], chain["C"], chain["A"]
    if p["sha256"] not in c["text"].upper() or p["task_id"] not in c["text"]:
        raise RuntimeError(f"{tag} C does not lock and identify P")
    if c["sha256"] not in a["text"].upper() or any(x["task_id"] not in a["text"] for x in (p,c,a)):
        raise RuntimeError(f"{tag} A does not lock C and identify P/C/A")
    excerpt = next((line.strip() for line in a["text"].splitlines()
                    if line.strip() and any(x in line for x in ("采用C","采用 C","接受C","接受 C","裁定C","裁定 C"))), "")
    if not excerpt:
        raise RuntimeError(f"{tag} A adoption excerpt missing")
    chain["excerpt"] = excerpt
    return chain

def c_member(text: str, item: str) -> tuple[int, str] | None:
    matches = []
    for n, line in enumerate(text.splitlines(keepends=True), 1):
        if line.lstrip().startswith("|"):
            cells = [x.strip().replace(chr(96), "").strip("*") for x in line.split("|")[1:-1]]
            first = cells[0].split(maxsplit=1)[0] if cells and cells[0] else ""
            if first == item:
                matches.append((n, line.rstrip("\r\n")))
    if len(matches) != 1:
        return None
    return matches[0]

def anchors_load() -> dict[str, str]:
    result = {}
    for path in (
        ROOT / "build/manifests/paragraphs.jsonl",
        ROOT / "build/manifests/paratext.jsonl",
        ROOT / "build/manifests/source-units.jsonl",
        ROOT / "build/manifests/volumes.jsonl",
    ):
        with path.open("r", encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                if "paragraph_id" in row and "zh_critical" in row:
                    result[row["paragraph_id"]] = row["zh_critical"]
                if "source_unit_id" in row and "heading_critical" in row:
                    result[f"{row['source_unit_id']}#heading"] = row["heading_critical"]
                if "volume_id" in row and "heading_critical" in row:
                    result[f"{row['volume_id']}#heading"] = row["heading_critical"]
    return result

def expand_keys(map_doc: dict[str, Any], keys: list[str]) -> list[str]:
    result = []
    for key in keys:
        if key not in map_doc["sources"]:
            raise RuntimeError(f"unknown source key {key}")
        row = map_doc["sources"][key]
        members = row.get("members", []) if row.get("kind") == "C-defined source bundle" else []
        for member in (members or [key]):
            if member not in map_doc["sources"]:
                raise RuntimeError(f"missing source bundle member {member}")
            if member not in result:
                result.append(member)
    return result

def build_sources(uses: dict[tuple[str,str], tuple[dict[str,Any],list[dict[str,str]]]],
                  pca_texts: dict[str,str]) -> tuple[list[dict[str,str]],dict[tuple[str,str,str],str]]:
    rows, ids = [], {}
    n = 1
    for (tag,key),(source,refs) in sorted(uses.items()):
        limits = source_limits(source)
        if not source_fact(source) or not limits:
            raise RuntimeError(f"{tag}/{key} source fact/limits missing")
        for sr in refs:
            if not sr["url"].startswith(("https://","http://")):
                raise RuntimeError(f"{tag}/{key} invalid URL")
            qual = source_qual(source,sr)
            access_record = sr.get("access_date") or source.get("access_date","")
            accessed = access_day(access_record)
            if not qual or not accessed:
                raise RuntimeError(f"{tag}/{key} qualification/access date missing")
            tier,kind,authority,publisher = source_class(source,sr)
            fact = source_ref_fact(tag,key,source,sr)
            sid = f"{SOURCE_PREFIX}{n:03d}"
            n += 1
            title_base = source.get("name") or source.get("title") or source.get("publisher_or_owner")
            title = (f"{title_base}｜{sr.get('locator')}" if title_base and len(refs)>1
                     else title_base or sr.get("locator") or sr["url"])
            pca = pca_texts.get(tag, "")
            locator_candidates = [sr["url"], sr.get("locator", ""), source.get("locator", "")]
            locator_candidates += re.findall(r"(?:oldid\s*\d+|ID\s*\d{3,})",
                                             str(sr.get("locator", "")), re.I)
            locator_candidates += re.findall(r"(?:oldid\s*\d+|ID\s*\d{3,})",
                                             str(source.get("name", "")), re.I)
            locator_candidates += re.findall(r"ID\s*\d{3,}", str(source.get("name", "")))
            locked_locator = ""
            locator_boundary = set("\t\r\n ])`<>，。；.")
            for candidate in locator_candidates:
                candidate = str(candidate)
                if not candidate:
                    continue
                for match in re.finditer(re.escape(candidate), pca):
                    end = match.end()
                    while end < len(pca) and pca[end] not in locator_boundary:
                        end += 1
                    if end == len(pca) or pca[end] in locator_boundary:
                        locked_locator = pca[match.start():end]
                        break
                if locked_locator:
                    break
            if not locked_locator:
                raise RuntimeError(f"{tag}/{key} source locator is not present in its locked P/C/A")
            notes = [
                "来源键="+key, "C资格="+clean(qual),
                "原访问记录="+clean(access_record),
                "C定位="+clean(sr.get("locator")),
                "原始URL="+sr["url"],
                "source-map-json="+clean(json.dumps(source,ensure_ascii=False,sort_keys=True)),
            ]
            for field in ("edition_note","edition","record_note","access_date_history"):
                if source.get(field):
                    notes.append(field+"="+clean(source[field]))
            rows.append({
                "source_id":sid,"tier":tier,"language":"zh","source_kind":kind,
                "authority_level":authority,"title":clean(f"{tag}/{key}｜{title}"),
                "publisher_or_owner":clean(publisher),"locator":locked_locator,
                "accessed_at":accessed,
                "allowed_use":clean(("来源资格用途：" if not source_ref_claimable(tag,key,sr) else "C窄事实：")+fact+"；C限制："+source_ref_limits(tag,key,source,sr)),
                "notes":clean("；".join(notes)),
            })
            ids[(tag,key,sr["url"])] = sid
    return rows,ids

def nested_evidence(map_doc: dict[str,Any], row: dict[str,Any]) -> list[dict[str,str]]:
    result = []
    for key in row_keys(row,"inherited_adjudication_keys"):
        entry = map_doc.get("inherited_adjudications",{}).get(key)
        if not entry:
            raise RuntimeError(f"{iid(row)} nested adjudication missing: {key}")
        if entry.get("counter_review_file") and entry.get("counter_review_sha256"):
            result.append({"path":entry["counter_review_file"],
                           "sha256":entry["counter_review_sha256"]})
        result.append({"path":entry["file"],"sha256":entry["sha256"]})
    return result

def make_group(record: dict[str,Any], claims: list[dict[str,str]], by_input: dict[str,list[str]],
               source_ids: dict[str,list[str]], source_meta: dict[str,dict[str,str]], pipeline: Any) -> dict[str,Any]:
    config,row,item=record["config"],record["row"],record["item"]
    chain=record["chain"]; ikey="item:"+item; claim_ids=sorted(by_input[ikey])
    positive=bool(claim_ids); member_line=record["c_row"]
    anchor=record["current"]["context_anchor"]
    anchor_lock={"anchor":anchor,"sha256":sha(record["anchor_text"].encode("utf-8"))}
    scope={"artifact":chain["C"]["ref"],"start_line":member_line[0],"end_line":member_line[0],
           "sha256":sha((member_line[1]+"\n").encode("utf-8"))}
    evidence=[]
    refs=[record["map_ref"],chain["P"]["ref"],chain["C"]["ref"],chain["A"]["ref"]]
    if record["overlay_ref"] and item == "NOM-003226": refs.append(record["overlay_ref"])
    refs.extend(record["nested_refs"])
    for r in refs:
        if r not in evidence: evidence.append(r)
    selected=record["selected"]; withdrawn=record["withdrawn"]
    comparison=record["comparison"]; considered=record["considered"]
    key_summary=("采用来源键="+(",".join(selected) or "无")
                 +"；比较／辨义键="+(",".join(comparison) or "无")
                 +"；只作限否／考虑键="+(",".join(considered) or "无")
                 +"；撤挂／拒用键="+(",".join(withdrawn) or "无"))
    delta=a_delta(row)
    a_lines="；".join(line.strip() for line in chain["A"]["text"].splitlines() if item in line)[:3000]
    rationale=(f"按{config[0]}真实锁P/C/A承接，A差分优先，再取C完整成员行；"
               f"输入={item}；C处置={clean(c_disposition(row))}；{key_summary}。")
    if delta: rationale+=" A逐项差分摘要="+clean(delta)
    if a_lines: rationale+=" A原文相关行="+clean(a_lines)
    for gap in record["gaps"]:
        rationale+=" 原映射有界限制="+clean(gap.get("scope",""))+"："+clean(gap.get("gap",""))
    if not positive: rationale+=" 本组不造正向claim；不追加／撤挂只限A/C明示范围，不声称穷尽查无来源。"
    interpretation=(f"当前词形={clean(record['current']['zh_form'])}；"
                    f"当前items.notes={clean(record['current'].get('notes',''))}；"
                    f"锁C原成员行={clean(member_line[1])}；A差分摘要={clean(delta) or '无'}；"
                    f"A相关原行={clean(a_lines) or '适用总裁定的逐行采用句'}。")
    limits=[f"按D758锚{anchor}及锁C当地边界消费。",
            "外证仅支持C所列窄事实，不外推小说机制、身份、直接借用或历史起源。",
            "C原成员行="+clean(member_line[1])]
    if delta: limits.append("A差分="+clean(delta))
    if comparison: limits.append("比较材料不证明小说对象同一或直接源流")
    if withdrawn: limits.append("撤挂来源仅记处置，不进入正向claim")
    for gap in record["gaps"]:
        limits.append("原映射限制 "+clean(gap.get("scope",""))+"："+clean(gap.get("gap","")))
    group={
        "group_id":f"{GROUP_PREFIX}{record['ordinal']:04d}","input_ids":[ikey],
        "mode":"reuse" if positive else "no-additional-external","item_ids":[item],
        "required_claim_ids":claim_ids,"rationale":clean(rationale),
        "in_book_interpretation":clean(interpretation),"limits":clean("；".join(limits)),
        "evidence":evidence,"local_anchors":[anchor_lock],"destination":None,
        "later_translation_guidance":"只供后续M3中文研究；本片段不拟英语候选。",
    }
    if positive:
        mem={"item_id":item,"claim_ids":claim_ids,"source_ids":sorted(set(source_ids[ikey])),
             "name_analysis_ids":[],"local_anchors":[anchor_lock],
             "adjudication_excerpt":chain["excerpt"],"projection_sha256":"",
             "input_ids":[ikey],"external_claims":[],"reviewed_scope":scope}
        inherited={
            "schema_version":2,
            "producer":{"task_id":chain["P"]["task_id"],"artifact":chain["P"]["ref"]},
            "counter_review":{"task_id":chain["C"]["task_id"],"artifact":chain["C"]["ref"],
                              "locks_producer_sha256":chain["P"]["sha256"]},
            "adjudication":{"task_id":chain["A"]["task_id"],"artifact":chain["A"]["ref"],
                            "locks_counter_review_sha256":chain["C"]["sha256"],
                            "disposition":"adopted-with-limits","disposition_excerpt":chain["excerpt"]},
            "members":[mem],
        }
        attachments=[]
        for nested in record["nested_refs"]:
            parent=next((chain[k]["ref"] for k in ("A","C","P")
                         if nested["sha256"] in chain[k]["text"].upper()),None)
            if parent:
                item_ref={"artifact":nested,"locked_by":parent}
                if item_ref not in attachments: attachments.append(item_ref)
        if attachments: inherited["attachments"]=attachments
        group["inherited_chain"]=inherited
        mem["projection_sha256"]=pipeline.canonical_payload_sha256(
            pipeline._m2_external_inherited_member_projection(
                group,mem,tables={"chinese-origins":claims,"name-analysis":[]},
                source_metadata=source_meta))
    return group

def load_pipeline() -> Any:
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(ROOT/"scripts"))
    import novel_pipeline
    return novel_pipeline

def validate(pipeline: Any, groups: list[dict[str,Any]], claims: list[dict[str,str]],
             sources: list[dict[str,str]], owners: dict[str,dict[str,str]],
             anchors: dict[str,str], forms: list[dict[str,str]]) -> tuple[dict[str,Any],dict[str,Any]]:
    census=pipeline.m2_external_input_census(owners)
    ids=[g["input_ids"][0] for g in groups]
    missing=[x for x in ids if x not in census]
    if missing: raise RuntimeError("IDs absent from standard census: "+", ".join(missing[:20]))
    scoped_census={x:census[x] for x in ids}
    scoped_owners={x.removeprefix("item:"):owners[x.removeprefix("item:")] for x in ids}
    tables={"chinese-origins":claims,"name-analysis":[],"forms":forms,"dossiers":[]}
    source_meta={x["source_id"]:x for x in sources}
    inherited_count=0
    for group in groups:
        if "inherited_chain" not in group: continue
        members,errors=pipeline._validate_m2_external_inherited_chain(
            group,item_owners=scoped_owners,tables=tables,source_metadata=source_meta,
            evidence_refs={(x["path"],x["sha256"]) for x in group["evidence"]},
            group_anchors={x["anchor"]:x["sha256"] for x in group["local_anchors"]},
            input_anchors={},receipts=None)
        inherited_count+=len(members)
        if errors:
            failed_gid=errors[0].split("/",1)[0]
            failed_group=next((x for x in groups if x["group_id"]==failed_gid),{})
            failed_members=failed_group.get("inherited_chain",{}).get("members",[])
            locator_debug=[]
            for member in failed_members:
                for sid in member.get("source_ids",[]):
                    locator_debug.append(sid+"="+str(source_meta.get(sid,{}).get("locator","<missing>")))
            raise RuntimeError("inherited validation: "+" | ".join(errors[:12])+"; locked locators="+repr(locator_debug))
    _,base_sources=read_tsv(SOURCES)
    source_header=list(pipeline.RESEARCH_SOURCE_HEADER)
    all_sources={x["source_id"]:x for x in base_sources}
    for x in sources:
        if x["source_id"] in all_sources: raise RuntimeError("source ID collision: "+x["source_id"])
        all_sources[x["source_id"]]=x
    doc={
        "schema_version":2,"source_critical_sha256":file_sha(CRITICAL),
        "input_locks":list(pipeline.M2_EXTERNAL_INPUT_LOCKS),
        "tp_source_migration":{
            "from_critical_sha256":pipeline.M2_EXTERNAL_TP_CRITICAL,
            "to_critical_sha256":file_sha(CRITICAL),
            "rationale":"沿现行入口已记AF047至D758迁移；本片段仅按D758锚定位，不重做TP。",
            "evidence":[ref("build/zh-critical.txt")]},
        "prior_snapshot":None,"dispositions":groups,
        "notes":"L499A四图280输入局部片段，不表示全池完整、PROJECT审裁或正式M2接受。",
    }
    with tempfile.TemporaryDirectory(prefix="late280-validation-",dir=JOB) as tmp:
        temp=Path(tmp); dpath=temp/"screening.json"; spath=temp/"sources.tsv"
        dpath.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        write_tsv(spath,source_header,list(all_sources.values()))
        manifest={"source_critical_sha256":doc["source_critical_sha256"],
                  "screening_evidence":{"path":dpath.relative_to(ROOT).as_posix(),"sha256":file_sha(dpath)}}
        original=pipeline.m2_external_input_census
        pipeline.m2_external_input_census=lambda _owners:scoped_census
        try:
            scoped=pipeline.validate_m2_external_screening(
                manifest,doc["source_critical_sha256"],item_owners=scoped_owners,
                tables=tables,context_anchors=anchors,research_sources_path=spath,receipts=None)
        finally:
            pipeline.m2_external_input_census=original
        if not scoped.get("valid") or not scoped.get("complete"):
            raise RuntimeError("scoped screening validation: "+" | ".join(scoped.get("errors",[])[:12]))
        scoped["local_inherited_member_count"]=inherited_count
        full=pipeline.validate_m2_external_screening(
            manifest,doc["source_critical_sha256"],item_owners=owners,tables=tables,
            context_anchors=anchors,research_sources_path=spath,receipts=None)
    if full.get("valid") or full.get("complete") or not any(
        "M2 screening missing inputs" in e for e in full.get("errors",[])
    ):
        raise RuntimeError("full census diagnostic did not show only the expected omission")
    return scoped,full

def main() -> None:
    for path,digest in LOCKS.items():
        if file_sha(ROOT/path)!=digest: raise RuntimeError("locked hash mismatch: "+path)
    pipeline=load_pipeline()
    ih,items_list=read_tsv(ITEMS); fh,forms=read_tsv(FORMS)
    if tuple(ih)!=tuple(pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]): raise RuntimeError("items schema mismatch")
    if tuple(fh)!=tuple(pipeline.NOMENCLATURE_TABLE_SCHEMAS["forms"]): raise RuntimeError("forms schema mismatch")
    items={x["item_id"]:x for x in items_list}; owners={x["item_id"]:x for x in items_list}
    if len(items)!=len(items_list): raise RuntimeError("duplicate current items")
    anchors=anchors_load()
    loaded=[]; all_ids=[]
    for config in MAPS:
        tag,path,count,*_ = config
        doc=read_json(ROOT/path)
        if len(doc.get("inputs",[]))!=count or len({iid(x) for x in doc["inputs"]})!=count:
            raise RuntimeError(f"{tag} input count/identity mismatch")
        chain=load_chain(tag,doc,config)
        overlay_ref=None
        if tag=="STARS35":
            overlay_path="data/nomenclature/discovery/r1-20261004-stars35.mapping-overlay.json"
            overlay_ref=ref(overlay_path)
            overlay=read_json(ROOT/overlay_path)
            if overlay.get("correction",{}).get("input_id")!="NOM-003226":
                raise RuntimeError("stars overlay does not identify NOM-003226")
        map_ref=ref(path)
        loaded.append((config,doc,chain,map_ref,overlay_ref))
        all_ids.extend(iid(x) for x in doc["inputs"])
    if len(all_ids)!=280 or len(set(all_ids))!=280: raise RuntimeError("not exactly 280 unique mapped inputs")
    if set(all_ids)-set(items): raise RuntimeError("mapped item absent: "+", ".join(sorted(set(all_ids)-set(items))))

    records=[]; uses={}; ordinal=1
    for config,doc,chain,map_ref,overlay_ref in loaded:
        tag=config[0]
        for row in doc["inputs"]:
            item=iid(row); current=items[item]; anchor=current["context_anchor"]
            if anchor not in anchors: raise RuntimeError(f"current anchor missing: {item}/{anchor}")
            c_row=c_member(chain["C"]["text"],item)
            if not c_row: raise RuntimeError(f"locked C row missing/ambiguous: {tag}/{item}")
            mapped=row_keys(row,"source_keys")
            withdrawn=withdrawn_keys(tag,row)
            considered=sorted(CONSIDERED_ONLY.get((tag,item),set()).intersection(mapped))
            raw=[x for x in mapped if x not in withdrawn and x not in considered]
            selected=expand_keys(doc,raw)
            for key in selected:
                source=doc["sources"][key]; refs=source_refs(source)
                if not source_fact(source) or not refs: raise RuntimeError(f"selected source lacks fact/URL {tag}/{item}/{key}")
                uses.setdefault((tag,key),(source,refs))
            records.append({
                "ordinal":ordinal,"config":config,"doc":doc,"chain":chain,
                "map_ref":map_ref,"overlay_ref":overlay_ref,"row":row,"item":item,
                "current":current,"anchor_text":anchors[anchor],"c_row":c_row,
                "nested_refs":nested_evidence(doc,row),"selected":selected,
                "withdrawn":sorted(set(withdrawn)),"considered":considered,
                "gaps":[g for g in doc.get("mapping_gaps",[]) if item in g.get("ids",[])],
            })
            ordinal+=1
    pca_texts={config[0]:"\n".join(chain[k]["text"] for k in ("P","C","A"))
               for config,_,chain,_,_ in loaded}
    source_rows,source_lookup=build_sources(uses,pca_texts)
    source_meta={x["source_id"]:x for x in source_rows}
    _,base_origins=read_tsv(ORIGINS); old_claims={x["claim_id"] for x in base_origins}
    if any(f"{CLAIM_PREFIX}{n:06d}" in old_claims for n in range(CLAIM_FIRST,CLAIM_LAST+1)):
        raise RuntimeError("reserved ZHOR range already occupied")
    if len(source_rows)>999: raise RuntimeError("reserved source range exceeded")

    claims=[]; by_input={}; ids_by_input={}; census_rows=[]; number=CLAIM_FIRST
    for record in records:
        config,row,doc,item=record["config"],record["row"],record["doc"],record["item"]
        tag=config[0]; ikey="item:"+item; selected=record["selected"]
        comparisons=sorted(set(selected).intersection(COMPARISONS.get((tag,item),set())))
        by_input[ikey]=[]; ids_by_input[ikey]=[]
        for key in selected:
            source=doc["sources"][key]; limits=source_limits(source)
            for sr in source_refs(source):
                if not source_ref_claimable(tag,key,sr):
                    continue
                fact=source_ref_fact(tag,key,source,sr)
                sid=source_lookup[(tag,key,sr["url"])]
                if number>CLAIM_LAST: raise RuntimeError(f"ZHOR reservation exhausted at {item}/{key}")
                claim_id=f"{CLAIM_PREFIX}{number:06d}"; number+=1
                source_row=source_meta[sid]; locator=source_row["locator"]
                comp=key in comparisons
                use_note=("仅作比较／辨义，不主张直接借用、源流或对象同一。" if comp
                          else "只按本项C/A明定的词义或名称背景使用，不外推小说机制或身份。")
                notes=[
                    f"输入={item}；图={tag}；来源键={key}",
                    "C资格="+clean(source_qual(source,sr)),
                    "C限制="+clean(limits),
                    "原访问记录="+clean(sr.get("access_date") or source.get("access_date","")),
                    "当前锚="+record["current"]["context_anchor"],
                    "C成员行="+clean(record["c_row"][1]),
                    use_note,
                ]
                if a_delta(row): notes.append("A差分摘要="+clean(a_delta(row)))
                if record["withdrawn"]: notes.append("同项撤挂键="+",".join(record["withdrawn"]))
                claims.append({
                    "claim_id":claim_id,"item_id":item,
                    "claim_type":"historical-sense" if source_row["source_kind"] in {"classical-text","scripture-edition"} else "established-sense",
                    "lineage":lineage(source,fact,sr["url"]),
                    "claim_text":clean(fact+"；"+use_note),"source_id":sid,
                    "locator":clean(locator),"evidence_excerpt_or_fact":clean(fact),
                    "accessed_at":source_row["accessed_at"],"evidence_receipt_id":"",
                    "status":"supported","notes":clean("；".join(notes)),
                })
                by_input[ikey].append(claim_id); ids_by_input[ikey].append(sid)
        record["comparison"]=comparisons
        record["group"]=make_group(record,claims,by_input,ids_by_input,source_meta,pipeline)
        census_rows.append({
            "map":config[1],"map_sha256":record["map_ref"]["sha256"],
            "input_id":ikey,"item_id":item,"zh_form":clean(record["current"]["zh_form"]),
            "research_status":record["current"]["research_status"],
            "source_status":record["current"]["source_status"],
            "context_anchor":record["current"]["context_anchor"],
            "map_disposition":clean(c_disposition(row)),
            "mapped_source_keys":",".join(row_keys(row,"source_keys")),
            "adopted_source_keys":",".join(selected),
            "comparison_source_keys":",".join(comparisons),
            "considered_only_source_keys":",".join(record["considered"]),
            "withdrawn_source_keys":",".join(record["withdrawn"]),
            "withdrawn_claim_ids":",".join(legacy_claim_withdrawals(row)),
            "revoked_claims":clean(json.dumps(row.get("revoked_claims",[]),ensure_ascii=False,sort_keys=True)),
        })
    groups=[x["group"] for x in records]
    if len(groups)!=280 or len({g["group_id"] for g in groups})!=280: raise RuntimeError("groups do not cover 280 inputs")
    if number-CLAIM_FIRST!=len(claims) or number-1>CLAIM_LAST: raise RuntimeError("claim range check failed")
    for expected,claim in enumerate(claims,CLAIM_FIRST):
        if claim["claim_id"]!=f"{CLAIM_PREFIX}{expected:06d}": raise RuntimeError("claim IDs not contiguous")
    scoped,full=validate(pipeline,groups,claims,source_rows,owners,anchors,forms)
    OUT.mkdir(parents=True,exist_ok=True)
    write_tsv(OUT/"chinese-origins.tsv",pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"],claims)
    write_tsv(OUT/"sources.tsv",pipeline.RESEARCH_SOURCE_HEADER,source_rows)
    write_tsv(OUT/"census.tsv",(
        "map","map_sha256","input_id","item_id","zh_form","research_status","source_status",
        "context_anchor","map_disposition","mapped_source_keys","adopted_source_keys",
        "comparison_source_keys","considered_only_source_keys","withdrawn_source_keys",
        "withdrawn_claim_ids","revoked_claims",
    ),census_rows)
    fragment={
        "schema_version":2,"source_critical_sha256":file_sha(CRITICAL),
        "input_locks":list(pipeline.M2_EXTERNAL_INPUT_LOCKS),
        "tp_source_migration":{
            "from_critical_sha256":pipeline.M2_EXTERNAL_TP_CRITICAL,
            "to_critical_sha256":file_sha(CRITICAL),
            "rationale":"沿现行入口已记AF047至D758迁移；本片段仅按D758锚定位，不重做TP。",
            "evidence":[ref("build/zh-critical.txt")]},
        "prior_snapshot":None,"dispositions":groups,
        "notes":"L499A四图280输入可复现挂接片段；不表示全池完整、PROJECT审裁或正式M2接受。",
    }
    (OUT/"input-dispositions.fragment.json").write_text(json.dumps(fragment,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    modes=Counter(g["mode"] for g in groups); map_counts=Counter(x["config"][0] for x in records)
    lines=[
        "# L499A 280-input attachment payload","",
        "Generated by generate_payload.py from the four locked maps, their original P/C/A, and the current D758 candidate. This is a partial fragment for PROJECT review and formal assembly; it is not accepted.","",
        f"- Inputs: {len(groups)} unique mapped IDs; per map: {dict(map_counts)}.",
        "- Census retains all 280 fixed inputs with their current candidate research/source status; the script does not filter or change statuses.",
        f"- Group modes: {dict(modes)}. Every input has one group. payload/census.tsv lists each input, current anchor/status, adopted/comparison/considered/withdrawn source-key split, old withdrawn claim IDs, and structured claim-level revocations separately from whole-key withdrawals.",
        "- NOM-003226 uses its actual item ID and locked C member row; the existing overlay is included as mechanical evidence and no old C bytes were edited.",
        f"- Claims: {len(claims)} rows, {claims[0]['claim_id'] if claims else 'none'} through {claims[-1]['claim_id'] if claims else 'none'}; reserved end ZHOR-{CLAIM_LAST:06d}.",
        f"- Sources: {len(source_rows)} rows, {source_rows[0]['source_id'] if source_rows else 'none'} through {source_rows[-1]['source_id'] if source_rows else 'none'}.",
        "- Withdrawn and considered-only keys create no positive claims. Comparison facts are labeled and do not assert direct borrowing or identity.",
        "- Source classes preserve the locked evidence: the dictionary records remain dictionaries even when they quote classics; the four Daoinfo records are institutional references (the C qualifications expressly deny a peer-reviewed paper); classical text and scripture source distinctions are retained. SOUL74/Q2's About page remains a source-qualification record only and produces no cultural claim. This batch has no CBETA URL. Original access history, source nature, and retrieval/edition limits remain in notes.",
        "- No external lookup, no new original-text research, no N1 JSON, no receipt, no formal-table write, and no status change.","",
        "## Locked chains","",
    ]
    for config,doc,chain,map_ref,overlay_ref in loaded:
        overlay_note=f"; overlay {overlay_ref['sha256']}" if overlay_ref else ""
        lines.append(f"- {config[1]} map {map_ref['sha256']}{overlay_note}; P {chain['P']['task_id']} {chain['P']['sha256']}; C {chain['C']['task_id']} {chain['C']['sha256']}; A {chain['A']['task_id']} {chain['A']['sha256']}.")
    lines += [
        f"- Current items.tsv {LOCKS['build/staging/m2-external-20261004-current-candidate/nomenclature/items.tsv']}.",
        f"- Current forms.tsv {LOCKS['build/staging/m2-external-20261004-current-candidate/nomenclature/forms.tsv']}.",
        f"- D758 critical text {LOCKS['build/zh-critical.txt']}.",
        f"- Live novel_pipeline.py {file_sha(ROOT/'scripts/novel_pipeline.py')}.",
        f"- Generator generate_payload.py {file_sha(JOB/'generate_payload.py')}.",
        f"- Payload hashes: origins {file_sha(OUT/'chinese-origins.tsv')}; sources {file_sha(OUT/'sources.tsv')}; census {file_sha(OUT/'census.tsv')}; fragment {file_sha(OUT/'input-dispositions.fragment.json')}.","",
        "## Local standard validation","",
        "- Standard inherited-member projection/check and validate_m2_external_screening were run against a scoped census containing only these 280 inputs.",
        f"- Scoped: valid={str(scoped['valid']).lower()}, complete={str(scoped['complete']).lower()}, {scoped['disposed_inputs']}/{scoped['input_total']}; inherited members={scoped['local_inherited_member_count']}.",
        f"- Full-census diagnostic: valid={str(full['valid']).lower()}, complete={str(full['complete']).lower()}, {full['disposed_inputs']}/{full['input_total']}; incomplete because this fragment omits the rest of M2, not a full-pool pass.",
        "- Validator temporary files were created under this job and removed.","",
        "Reproduce with py -3 generate_payload.py from this job directory. PROJECT still must verify the fragment, unify name-analysis projections, and run the authorized m2-repair-assemble route. This payload is not M2 acceptance.",
    ]
    (JOB/"handoff.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps({
        "inputs":len(groups),"groups_by_mode":dict(modes),"claims":len(claims),
        "sources":len(source_rows),"scoped_valid":scoped["valid"],
        "scoped_complete":scoped["complete"],"scoped_disposed":scoped["disposed_inputs"],
        "scoped_total":scoped["input_total"],"inherited_members":scoped["local_inherited_member_count"],
        "full_valid":full["valid"],"full_complete":full["complete"],
        "full_disposed":full["disposed_inputs"],"full_total":full["input_total"],
    },ensure_ascii=False,indent=2))

if __name__ == "__main__":
    main()
