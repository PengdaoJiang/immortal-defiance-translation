#!/usr/bin/env python3
"""Rebuild the first-388 M2 v2 attachment fragment from its locked inputs."""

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
PAYLOAD = JOB / "payload"
MAP_PATH = ROOT / "data/nomenclature/discovery/r1-20261004-first388.attachment-map.json"
ITEMS_PATH = ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature/items.tsv"
FORMS_PATH = ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature/forms.tsv"
PIPELINE_PATH = ROOT / "scripts/novel_pipeline.py"
TASK_LOCKED_PIPELINE_SHA256 = "8A68D1C1BB4BFCB54CCF26177B80B47204363550564B6B3BF4053045AA5C6951"
# The shared workspace changed this file after the task was dispatched. Pin the
# observed live version so this reproducible helper fails closed if it changes
# again; the handoff records the task/live mismatch explicitly.
OBSERVED_LIVE_PIPELINE_SHA256 = "AF88D8CD837121343A778F44CE8BDB56441D74707E378C3E7BC33DAF6C14067E"
PARAGRAPHS_PATH = ROOT / "build/manifests/paragraphs.jsonl"
PARATEXT_PATH = ROOT / "build/manifests/paratext.jsonl"
UNITS_PATH = ROOT / "build/manifests/source-units.jsonl"
VOLUMES_PATH = ROOT / "build/manifests/volumes.jsonl"
CRITICAL_PATH = ROOT / "build/zh-critical.txt"
EXISTING_SOURCES_PATH = ROOT / "data/research/sources.tsv"

EXPECTED = {
    MAP_PATH: "EF5F0D1E8A1BA0B6835965DFC16E9981569D9E805ADE287DDEC0E65A8DAAFFD3",
    ITEMS_PATH: "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF",
    FORMS_PATH: "4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04",
}

P_TASK = "01a102c7-cca7-7d82-a8e1-8585b3d48f5b"
MAIN_TASK = "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"
P_REF = {
    "path": "build/cli-construction/resume-m2-bounded-research-20261004-a/job-01/screening-successor.md",
    "sha256": "55B3D2D23CB60D4058D497D4CDBBFE34E858BABA379369325A8B2837DD019453",
}
CHAIN = {
    "first-positive-four": {
        "counter_task": "01a102e1-3571-7173-96aa-1ccddc453066",
        "counter": {
            "path": "data/nomenclature/discovery/r1-20261004-first-positive-four.counter-review.md",
            "sha256": "35D1262281C00E4FC25C328E15DAB4C53139C7FCF65F519DA8EBBD07A413577C",
        },
        "adjudication": {
            "path": "data/nomenclature/discovery/r1-20261004-first-positive-four.adjudication.md",
            "sha256": "EE11727CC6C2C541299EA33DE00083B6879AF5355CD26FE7B203632695836957",
        },
        "counter_lock": P_REF["sha256"],
        "adjudication_lock": "35D1262281C00E4FC25C328E15DAB4C53139C7FCF65F519DA8EBBD07A413577C",
        "disposition_excerpt": "采用 C 逐行限定后的 170 项，撤回其余 38 项本轮泛挂。",
        "member_excerpt": "采用清单以 C 的四张完整成员表为逐项附件",
    },
    "first-remaining-positive": {
        "counter_task": "01a10303-dfa1-7512-8fe0-fd5bdbc72b36",
        "counter": {
            "path": "data/nomenclature/discovery/r1-20261004-first-remaining-positive.counter-review.md",
            "sha256": "4DA5F88F3171F385E47E47C78324013461C32829A5D5FDAE5865800F98749645",
        },
        "adjudication": {
            "path": "data/nomenclature/discovery/r1-20261004-first-remaining-positive.adjudication.md",
            "sha256": "A16DFDB6583B2A620ABAD9F00B3334E86CF1767CEF69506570B12DE6D7E5D16E",
        },
        "counter_lock": P_REF["sha256"],
        "adjudication_lock": "4DA5F88F3171F385E47E47C78324013461C32829A5D5FDAE5865800F98749645",
        "disposition_excerpt": "采用独立反审的 164 项受限保留、14 项撤挂、2 项转挂。",
        "member_excerpt": "完整采用附件为 C 的 180 行及来源—限制映射",
    },
}

MATERIAL_CHAIN = {
    "producer_task": "01a103bb-e5a6-7d73-9882-dec9ebf2ce82",
    "counter_task": "01a103e2-e668-71e3-8837-81bb7afb2d4c",
    "adjudication_task": MAIN_TASK,
    "producer": {
        "path": "data/nomenclature/discovery/r1-20261004-material-kind.producer.md",
        "sha256": "A4F7EF9691916AED21BF172FDD6D310172CF4428F3547EEB0D36E04B120A98F2",
    },
    "producer_json": {
        "path": "data/nomenclature/discovery/r1-20261004-material-kind.producer.json",
        "sha256": "4EC75DE55AE64A2B688F559F8F36D3FF5AA2CFFA7C0DD4851C93CDA6EDA7FD05",
    },
    "counter": {
        "path": "data/nomenclature/discovery/r1-20261004-material-kind.counter-review.md",
        "sha256": "C61033F9E1CDFB5FEDC0725FDC53CDD47FBFEC18A60B904BC816D45874AE27B7",
    },
    "adjudication": {
        "path": "data/nomenclature/discovery/r1-20261004-material-kind.adjudication.md",
        "sha256": "B9E51C03449C0CC33BAD1C719B9D9E5609DE4EF2F646D1A6BCB393995B76151A",
    },
}

ITEM_START = 7252
ITEM_END = 9251


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def require_hash(path: Path, expected: str) -> None:
    actual = sha256_file(path)
    if actual != expected:
        raise RuntimeError(f"locked input hash mismatch: {path} expected {expected}, got {actual}")


def repo_ref(ref: dict[str, str]) -> Path:
    return ROOT / ref["path"]


def ref_for(path: Path) -> dict[str, str]:
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256_file(path)}


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames is None:
            raise RuntimeError(f"missing TSV header: {path}")
        return list(reader.fieldnames), list(reader)


def write_tsv(path: Path, header: list[str] | tuple[str, ...], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(header), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def clean_cell(value: Any) -> str:
    if value is None:
        return ""
    return str(value).replace("\r", " ").replace("\n", " ").replace("\t", " ")


def markdown_urls(text: str) -> list[str]:
    found: list[str] = []
    cursor = 0
    while True:
        marker = text.find("](", cursor)
        if marker < 0:
            break
        start = marker + 2
        depth = 0
        end = start
        while end < len(text):
            char = text[end]
            if char == "(":
                depth += 1
            elif char == ")":
                if depth == 0:
                    break
                depth -= 1
            end += 1
        candidate = text[start:end].strip()
        if candidate.startswith(("https://", "http://")):
            found.append(candidate)
        cursor = end + 1
    return found


def source_urls(source: dict[str, Any]) -> list[str]:
    record = str(source.get("c_source_record", ""))
    linked = markdown_urls(record)
    urls: list[str] = []
    for raw in source.get("url", []) or []:
        matches = [u for u in linked if u.startswith(raw) or raw.startswith(u)]
        resolved = max(matches, key=len) if matches else raw
        if resolved and resolved not in urls:
            urls.append(resolved)
    nav = source.get("navigation_only_url")
    if nav:
        urls = [url for url in urls if url != nav]
    return urls


def source_contract(source: dict[str, Any], urls: list[str]) -> tuple[str, str, str, str]:
    hosts = {urlparse(url).hostname or "" for url in urls}
    if not hosts:
        raise RuntimeError(f"no supported URL host for {source['source_key']}")
    if all(host in {"dict.revised.moe.edu.tw", "dict.concised.moe.edu.tw", "sutian.moe.edu.tw"} for host in hosts):
        return "authoritative-reference", "dictionary", "institutional", "台湾教育部词典"
    if all(host == "zh.daoinfo.org" for host in hosts):
        return "authoritative-reference", "institutional-reference", "scholarly", "蓬瀛仙馆道教文化中心资料库"
    if all(host == "pedia.cloud.edu.tw" for host in hosts):
        return "authoritative-reference", "institutional-reference", "institutional", "国家教育研究院／台湾教育部教育云"
    if all(host in {"raw.githubusercontent.com", "tripitaka.cbeta.org"} for host in hosts):
        return "primary-source", "critical-edition", "primary", "CBETA 汉文电子文本"
    if all(host == "ctext.org" for host in hosts):
        return "primary-source", "classical-text", "primary", "中国哲学书电子化计划中文文本"
    if all(host == "zh.wikisource.org" for host in hosts):
        return "primary-source", "classical-text", "primary", "维基文库固定版转录"
    if all(host == "www.npm.gov.tw" for host in hosts):
        return "peer-reviewed-research", "journal-article", "scholarly", "国立故宫博物院"
    if hosts <= {"dict.revised.moe.edu.tw", "dict.concised.moe.edu.tw", "sutian.moe.edu.tw", "zh.daoinfo.org"}:
        return "authoritative-reference", "institutional-reference", "institutional", "机构中文参考资料（具体页面见定位与限制）"
    raise RuntimeError(f"unclassified source host(s) for {source['source_key']}: {sorted(hosts)}")


def lineage_for(source: dict[str, Any], urls: list[str]) -> str:
    text = " ".join(
        str(source.get(field, ""))
        for field in ("source_key", "locator", "qualification", "narrow_limit", "c_source_record")
    )
    lower = text.lower()
    if any(token in text for token in ("佛教", "佛陀", "佛典", "佛家", "禅宗", "六道")):
        return "chinese-buddhist"
    if any(token in text for token in ("儒学", "儒家", "儒教")):
        return "confucian"
    if any(token in text for token in ("医理", "医学", "中医", "药理")):
        return "medical"
    if any(token in text for token in ("外丹", "内丹", "炼丹", "金丹", "丹道")):
        return "alchemy"
    if any(token in text for token in ("道教", "道家", "修仙", "修真", "道士", "道门")):
        return "daoist-religious"
    if any(token in text for token in ("古籍", "原典", "诗", "经文", "典籍")):
        return "classical"
    if any((urlparse(url).hostname or "") in {"ctext.org", "zh.wikisource.org"} for url in urls):
        return "classical"
    if "现代" in text or "网络" in text or "互联网" in text:
        return "modern"
    return "institutional"


def claim_type_for(source: dict[str, Any], urls: list[str]) -> str:
    hosts = {urlparse(url).hostname or "" for url in urls}
    if hosts & {"ctext.org", "zh.wikisource.org"}:
        return "historical-sense"
    if any(token in str(source.get("narrow_limit", "")) for token in ("典故", "引诗", "成语源", "引文")):
        return "allusion"
    return "established-sense"


def add_anchor_manifest(path: Path, anchors: dict[str, str]) -> None:
    if not path.exists():
        raise RuntimeError(f"missing locked context manifest: {path}")
    with path.open("r", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if "paragraph_id" in row and "zh_critical" in row:
                anchors[row["paragraph_id"]] = row["zh_critical"]
            if "source_unit_id" in row and "heading_critical" in row:
                anchors[f"{row['source_unit_id']}#heading"] = row["heading_critical"]
            if "volume_id" in row and "heading_critical" in row:
                anchors[f"{row['volume_id']}#heading"] = row["heading_critical"]


def exact_line_scope(text: str, expected_row: str, artifact_ref: dict[str, str]) -> dict[str, Any]:
    lines = text.splitlines(keepends=True)
    indexes = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == expected_row]
    if len(indexes) != 1:
        raise RuntimeError(f"member row must occur exactly once in locked C: found {len(indexes)}: {expected_row}")
    index = indexes[0]
    selected = lines[index]
    return {
        "artifact": artifact_ref,
        "start_line": index + 1,
        "end_line": index + 1,
        "sha256": sha256_text(selected),
    }


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def locked_docs(map_doc: dict[str, Any]) -> tuple[dict[str, dict[str, str]], dict[str, str]]:
    for ref in map_doc["locks"]:
        require_hash(repo_ref(ref), ref["sha256"])
    docs: dict[str, dict[str, str]] = {}
    for batch, chain in CHAIN.items():
        for label, ref in (("counter", chain["counter"]), ("adjudication", chain["adjudication"])):
            docs[f"{batch}:{label}"] = {**ref, "text": repo_ref(ref).read_text(encoding="utf-8")}
        docs[f"{batch}:producer"] = {**P_REF, "text": repo_ref(P_REF).read_text(encoding="utf-8")}
        for role, task in (("counter", chain["counter_task"]), ("adjudication", MAIN_TASK)):
            del task  # identities are bound below from the locked A text and fixed predecessor contract.
    for ref in (P_REF, *(chain["counter"] for chain in CHAIN.values()), *(chain["adjudication"] for chain in CHAIN.values())):
        require_hash(repo_ref(ref), ref["sha256"])
    for key in ("first-positive-four", "first-remaining-positive"):
        chain = CHAIN[key]
        atext = docs[f"{key}:adjudication"]["text"]
        if chain["disposition_excerpt"] not in atext or chain["member_excerpt"] not in atext:
            raise RuntimeError(f"locked A adoption excerpt missing for {key}")
        if P_TASK not in atext or chain["counter_task"] not in atext or MAIN_TASK not in atext:
            raise RuntimeError(f"locked P/C/A task identity missing from A: {key}")
    return docs, {key: value["text"] for key, value in docs.items()}


def expand_source_keys(input_row: dict[str, Any], source_map: dict[str, dict[str, Any]]) -> list[str]:
    result: list[str] = []
    item_id = input_row["nom_id"]
    for original_key in input_row.get("source_keys", []):
        if original_key not in source_map:
            raise RuntimeError(f"input {input_row['nom_id']} references unknown source_key {original_key}")
        row = source_map[original_key]
        if row.get("source_type") == "inherited-literary-chain":
            expanded = row.get("external_source_keys", [])
            if not expanded:
                raise RuntimeError(f"inherited source has no explicit external source keys: {original_key}")
            for key in expanded:
                if key not in source_map or source_map[key].get("source_type") != "external":
                    raise RuntimeError(f"unresolvable inherited external source key {key} from {original_key}")
                # A chain may cite more than one background source, while its
                # own C member table applies only a subset to this item. The
                # source map's item list is the binding; never fan out all
                # chain sources to every member.
                if item_id in source_map[key].get("applied_input_ids", []) and key not in result:
                    result.append(key)
        elif row.get("source_type") == "external":
            if original_key not in result:
                result.append(original_key)
        else:
            raise RuntimeError(f"unsupported source type for adopted key {original_key}: {row.get('source_type')}")
    return result


def build_source_rows(
    map_doc: dict[str, Any],
    source_map: dict[str, dict[str, Any]],
    docs: dict[str, dict[str, str]],
    all_doc_texts: list[str],
    adopted: list[dict[str, Any]],
    pipeline: Any,
) -> tuple[list[dict[str, str]], dict[str, str], dict[str, list[str]]]:
    used: set[str] = set()
    keys_by_item: dict[str, list[str]] = {}
    for item in adopted:
        keys = expand_source_keys(item, source_map)
        if not keys:
            raise RuntimeError(f"positive input lacks a qualifying external source: {item['nom_id']}")
        keys_by_item[item["nom_id"]] = keys
        for key in keys:
            src = source_map[key]
            if item["nom_id"] not in src.get("applied_input_ids", []):
                raise RuntimeError(f"source {key} is not explicitly applied to {item['nom_id']} in locked source mapping")
            if item["nom_id"] in src.get("withdrawn_input_ids", []):
                raise RuntimeError(f"source {key} is both adopted and withdrawn for {item['nom_id']}")
            used.add(key)

    refs: dict[str, str] = {}
    output: list[dict[str, str]] = []
    for index, key in enumerate(sorted(used), start=1):
        src = source_map[key]
        urls = source_urls(src)
        if not urls:
            raise RuntimeError(f"adopted source has no locatable URL in locked C source row: {key}")
        if not src.get("access_date"):
            raise RuntimeError(f"adopted source has no original access date: {key}")
        c_record = str(src.get("c_source_record", ""))
        if not any(c_record in text for text in all_doc_texts):
            raise RuntimeError(f"locked source row is not present in its original P/C/A evidence: {key}")
        if not any(url in text for url in urls for text in all_doc_texts):
            raise RuntimeError(f"no exact adopted URL is locatable in P/C/A evidence: {key}")
        source_id = f"SRC-M2-F388-{index:03d}"
        tier, source_kind, authority, publisher = source_contract(src, urls)
        c_locator = clean_cell(src.get("locator", ""))
        source_title = f"{key}｜{c_locator or urls[0]}"
        factual_scope = source_claim_text(src)
        notes_parts = [
            f"锁定C来源键={key}。",
            f"C资格={clean_cell(src.get('qualification', ''))}",
            f"C限界={clean_cell(src.get('narrow_limit', ''))}",
            "C原来源行=" + clean_cell(c_record),
            "C记录URL=" + "；".join(urls),
        ]
        for field in ("access_date_history", "record_note"):
            if src.get(field):
                notes_parts.append(f"{field}={clean_cell(src[field])}")
        row = {
            "source_id": source_id,
            "tier": tier,
            "language": "zh",
            "source_kind": source_kind,
            "authority_level": authority,
            "title": clean_cell(source_title),
            "publisher_or_owner": publisher,
            "locator": urls[0],
            "accessed_at": str(src["access_date"]),
            "allowed_use": clean_cell(factual_scope + "；适用范围及限制=" + str(src.get("narrow_limit", ""))),
            "notes": clean_cell("；".join(notes_parts)),
        }
        refs[key] = source_id
        output.append(row)

    if len(output) > 999:
        raise RuntimeError(f"source ID range pressure: {len(output)} rows exceed 001-999 allocation")
    return output, refs, keys_by_item


def c_local_row(item: dict[str, Any]) -> str:
    return str(item.get("local_adjudication_override", {}).get("text", ""))


def build_claims(
    adopted: list[dict[str, Any]],
    source_map: dict[str, dict[str, Any]],
    source_refs: dict[str, str],
    source_rows: list[dict[str, str]],
    current_items: dict[str, dict[str, str]],
    material_text: str,
    pipeline: Any,
) -> tuple[list[dict[str, str]], dict[str, list[str]], dict[str, list[str]]]:
    registry_by_id = {row["source_id"]: row for row in source_rows}
    claim_rows: list[dict[str, str]] = []
    claims_by_item: dict[str, list[str]] = {}
    source_ids_by_item: dict[str, list[str]] = {}
    number = ITEM_START
    for item in sorted(adopted, key=lambda row: row["nom_id"]):
        item_id = item["nom_id"]
        claims_by_item[item_id] = []
        item_source_ids: set[str] = set()
        for key in expand_source_keys(item, source_map):
            src = source_map[key]
            source_id = source_refs[key]
            registry_row = registry_by_id[source_id]
            limit = clean_cell(src.get("narrow_limit", ""))
            if not limit:
                raise RuntimeError(f"adopted C source row lacks a usable narrow limit: {key}")
            fact = clean_cell(source_claim_text(src))
            claim_id = f"ZHOR-{number:06d}"
            if number > ITEM_END:
                raise RuntimeError(f"claim ID range pressure: need beyond ZHOR-{ITEM_END:06d}")
            number += 1
            c_record = clean_cell(src.get("c_source_record", ""))
            local_c = clean_cell(item["c_row"])
            local_note = clean_cell(current_items[item_id].get("notes", ""))
            notes = [
                f"继承锁定C的source_key={key}，不新研究；本输入=NOM={item_id}。",
                "来源限界原文=" + limit,
                "来源行原文=" + c_record,
                "成员行原文=" + local_c,
                "当前items.notes=" + local_note,
            ]
            if item_id == "NOM-000568":
                if not material_text:
                    raise RuntimeError("NOM-000568 material-kind A/C difference is missing")
                notes.append("后出material-kind P/C/A覆盖差分=" + clean_cell(material_text))
                notes.append("此S26仅作丹药／炼药语域背景；不支持助冲击问鼎、破关概率或吞服药效。")
            row = {
                "claim_id": claim_id,
                "item_id": item_id,
                "claim_type": claim_type_for(src, source_urls(src)),
                "lineage": lineage_for(src, source_urls(src)),
                "claim_text": fact,
                "source_id": source_id,
                "locator": clean_cell(src.get("locator", "")) + "；" + registry_row["locator"],
                "evidence_excerpt_or_fact": c_record,
                "accessed_at": str(src["access_date"]),
                "evidence_receipt_id": "",
                "status": "supported",
                "notes": clean_cell("；".join(notes)),
            }
            claim_rows.append(row)
            claims_by_item[item_id].append(claim_id)
            item_source_ids.add(source_id)
        source_ids_by_item[item_id] = sorted(item_source_ids)
    if not ITEM_START <= number - 1 <= ITEM_END:
        raise RuntimeError(f"claim count/range invalid: allocated through {number - 1}")
    return claim_rows, claims_by_item, source_ids_by_item


def source_claim_text(source: dict[str, Any]) -> str:
    """Use C's factual source cell when the map key is an existing ZHOR row."""
    key = str(source.get("source_key", ""))
    record = str(source.get("c_source_record", ""))
    if key.startswith("ZHOR-") and "&#124;" in record:
        text = record.split("&#124;", 1)[1].split("|", 1)[0].strip()
        text = re.sub(r"[；;]\s*20[0-9]{2}-[0-9]{2}-[0-9]{2}\s*$", "", text).strip()
        if text:
            return text
    return str(source.get("narrow_limit", ""))


def material_override(map_item: dict[str, Any], material_text: str) -> str:
    override = map_item.get("local_adjudication_override")
    if not override:
        return ""
    text = str(override.get("text", ""))
    if not text or text not in material_text:
        raise RuntimeError("NOM-000568 map override is not verbatim in locked material-kind adjudication")
    return text


def make_groups(
    map_doc: dict[str, Any],
    source_map: dict[str, dict[str, Any]],
    current_items: dict[str, dict[str, str]],
    context_anchors: dict[str, str],
    docs: dict[str, dict[str, str]],
    claims_by_item: dict[str, list[str]],
    source_ids_by_item: dict[str, list[str]],
    source_map_keys_by_item: dict[str, list[str]],
    pipeline: Any,
    material_docs: list[dict[str, str]],
) -> list[dict[str, Any]]:
    material_text = repo_ref(MATERIAL_CHAIN["adjudication"]).read_text(encoding="utf-8")
    base_refs: dict[str, list[dict[str, str]]] = {}
    for batch, chain in CHAIN.items():
        base_refs[batch] = [P_REF, chain["counter"], chain["adjudication"]]
    result: list[dict[str, Any]] = []
    c_texts = {
        batch: docs[f"{batch}:counter"]["text"]
        for batch in CHAIN
    }
    for index, item in enumerate(map_doc["inputs"], start=1):
        item_id = item["nom_id"]
        owner = current_items[item_id]
        anchor = owner["context_anchor"]
        if anchor not in context_anchors:
            raise RuntimeError(f"current local paragraph/title anchor is missing: {item_id}/{anchor}")
        anchor_lock = {"anchor": anchor, "sha256": sha256_text(context_anchors[anchor])}
        batch = item["batch"]
        chain = CHAIN[batch]
        c_scope = exact_line_scope(c_texts[batch], item["c_row"], chain["counter"])
        is_positive = item["c_disposition"] not in {"撤", "撤挂"}
        source_keys = source_map_keys_by_item.get(item_id, [])
        current_note = clean_cell(owner.get("notes", ""))
        c_row = clean_cell(item["c_row"])
        evidence = list(base_refs[batch])
        rationale_bits = [
            f"逐项采用锁定A/C对{item_id}的实际处置；当前C行={c_row}",
            f"C原source_keys={','.join(item.get('source_keys', [])) or '无'}",
            f"C撤挂source_keys={','.join(item.get('withdrawn_source_keys', [])) or '无'}",
            f"C比较source_keys={','.join(item.get('comparison_source_keys', [])) or '无'}",
        ]
        inherited_limits = []
        for source_key in item.get("source_keys", []):
            inherited_source = source_map[source_key]
            if inherited_source.get("source_type") == "inherited-literary-chain":
                inherited_limits.append(
                    f"C列继承链键={source_key}；只沿本条完整C成员行消费该链，不将同链其他成员的结论泛挂。"
                )
        if inherited_limits:
            rationale_bits.extend(inherited_limits)
        interp = "当前候选items.notes（原样）=" + current_note + "；锁定C成员行（原样）=" + c_row
        limits = "锁定C成员行（原样）=" + c_row
        if inherited_limits:
            limits += "；" + "；".join(inherited_limits)
        group: dict[str, Any] = {
            "group_id": f"M2-SCREEN-F388-{index:04d}",
            "input_ids": [f"item:{item_id}"],
            "mode": "reuse" if is_positive else "no-additional-external",
            "item_ids": [item_id],
            "required_claim_ids": sorted(claims_by_item.get(item_id, [])),
            "rationale": "；".join(rationale_bits),
            "in_book_interpretation": interp,
            "limits": limits,
            "evidence": evidence,
            "local_anchors": [anchor_lock],
            "destination": None,
            "later_translation_guidance": "仅作为中文背景和当地义界输入后续M3；此处不拟英语名称。",
        }
        if is_positive:
            if not group["required_claim_ids"]:
                raise RuntimeError(f"positive input has no emitted claim IDs: {item_id}")
            if item_id == "NOM-000568":
                override = material_override(item, material_text)
                if len(material_docs) != 4:
                    raise RuntimeError("material-kind side chain evidence incomplete")
                evidence.extend(material_docs)
                group["evidence"] = evidence
                group["in_book_interpretation"] = (
                    "后出身份与功能主裁差分优先；current items义界=" + current_note
                    + "；material-kind A原裁差=" + clean_cell(override)
                    + "；丹药S26背景仅留外丹／炼药语域，不用于原C的‘助冲击问鼎’释义。"
                    + "；锁定C成员行=" + c_row
                )
                group["limits"] = (
                    "当前NOM-000568为护命artifact：537P18—21姚惜雪说明携带元神、血肉烙印并牵引代死；"
                    "537P24—27旁白说明赠物为废丹；535P43八成是姚惜雪对先到问鼎后进入目的地计划的估计。"
                    "不把此信息前置到535首现，不称可用吞服丹药。S26仅保丹药／炼药语域背景。"
                    "material-kind反审C锁=" + MATERIAL_CHAIN["counter"]["sha256"]
                    + "；A锁=" + MATERIAL_CHAIN["adjudication"]["sha256"]
                    + "；原C行=" + c_row
                )
                group["rationale"] += "；NOM-000568后出material-kind裁差优先，保artifact，排除助冲击问鼎／破关概率／吞服效果"
            inherited = {
                "schema_version": 2,
                "producer": {"task_id": P_TASK, "artifact": P_REF},
                "counter_review": {
                    "task_id": chain["counter_task"],
                    "artifact": chain["counter"],
                    "locks_producer_sha256": chain["counter_lock"],
                },
                "adjudication": {
                    "task_id": MAIN_TASK,
                    "artifact": chain["adjudication"],
                    "locks_counter_review_sha256": chain["adjudication_lock"],
                    "disposition": "adopted-with-limits",
                    "disposition_excerpt": chain["disposition_excerpt"],
                },
                "members": [],
            }
            member = {
                "item_id": item_id,
                "claim_ids": sorted(claims_by_item[item_id]),
                "source_ids": source_ids_by_item[item_id],
                "name_analysis_ids": [],
                "local_anchors": [anchor_lock],
                "adjudication_excerpt": chain["member_excerpt"],
                "projection_sha256": "",
                "input_ids": [f"item:{item_id}"],
                "external_claims": [],
                "reviewed_scope": c_scope,
            }
            inherited["members"].append(member)
            group["inherited_chain"] = inherited
            member["projection_sha256"] = pipeline.canonical_payload_sha256(
                pipeline._m2_external_inherited_member_projection(
                    group,
                    member,
                    tables={"chinese-origins": claims_by_item["__rows__"], "name-analysis": []},
                    source_metadata=claims_by_item["__source_metadata__"],
                )
            )
        else:
            if group["required_claim_ids"]:
                raise RuntimeError(f"excluded input unexpectedly has adopted claims: {item_id}")
            group["rationale"] += (
                "；本裁仅撤本轮关联，不宣称穷尽查无源、不改输入或名称身份；"
                "无新inherited_chain，按当前有限核对政策留作风险抽查。"
            )
            group["limits"] += "；撤挂范围限于本次C/A明示的关联，保留其他可能背景与不确定性。"
        result.append(group)
    return result


def load_pipeline() -> Any:
    # Importing the repository module must not emit __pycache__ outside this job.
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT / "scripts"))
    import novel_pipeline  # type: ignore

    return novel_pipeline


def run_local_standard_validation(
    pipeline: Any,
    groups: list[dict[str, Any]],
    claims: list[dict[str, str]],
    sources: list[dict[str, str]],
    item_owners: dict[str, dict[str, str]],
    context_anchors: dict[str, str],
    forms: list[dict[str, str]],
) -> tuple[dict[str, Any], dict[str, Any]]:
    # Exercise the production validator in an explicit 388-input fixture. Its
    # census and active-owner universe are scoped together; this cannot certify
    # any omitted M2 input or the PROJECT-level acceptance.
    full_census = pipeline.m2_external_input_census(item_owners)
    scoped_ids = [group["input_ids"][0] for group in groups]
    if any(key not in full_census for key in scoped_ids):
        missing = [key for key in scoped_ids if key not in full_census]
        raise RuntimeError(f"fragment input IDs absent from standard census: {missing[:8]}")
    scoped_census = {key: full_census[key] for key in scoped_ids}
    scoped_owners = {key.removeprefix("item:"): item_owners[key.removeprefix("item:")] for key in scoped_ids}
    source_header = list(pipeline.RESEARCH_SOURCE_HEADER)
    claim_table = {"chinese-origins": claims, "name-analysis": [], "forms": forms, "dossiers": []}
    source_metadata = {row["source_id"]: row for row in sources}
    inherited_error_count = 0
    inherited_member_count = 0
    for group in groups:
        if "inherited_chain" not in group:
            continue
        rows, errors = pipeline._validate_m2_external_inherited_chain(
            group,
            item_owners=scoped_owners,
            tables=claim_table,
            source_metadata=source_metadata,
            evidence_refs={(ref["path"], ref["sha256"]) for ref in group["evidence"]},
            group_anchors={lock["anchor"]: lock["sha256"] for lock in group["local_anchors"]},
            input_anchors={},
            receipts=None,
        )
        inherited_error_count += len(errors)
        inherited_member_count += len(rows)
        if errors:
            raise RuntimeError("standard inherited-chain member validation failed: " + " | ".join(errors[:8]))
    if inherited_member_count != sum("inherited_chain" in group for group in groups):
        raise RuntimeError(f"inherited member count mismatch: {inherited_member_count}")

    # Create only ephemeral files under this job for the standard JSON-path
    # contract; remove them immediately after validation.
    full_source_rows, _ = read_tsv(EXISTING_SOURCES_PATH)
    if tuple(full_source_rows) != tuple(source_header):
        raise RuntimeError("current source registry header drift")
    _, existing_sources = read_tsv(EXISTING_SOURCES_PATH)
    all_sources_by_id = {row["source_id"]: row for row in existing_sources}
    for row in sources:
        if row["source_id"] in all_sources_by_id:
            raise RuntimeError(f"new source ID collides with registry: {row['source_id']}")
        all_sources_by_id[row["source_id"]] = row
    all_sources = list(all_sources_by_id.values())

    tp_migration = {
        "from_critical_sha256": pipeline.M2_EXTERNAL_TP_CRITICAL,
        "to_critical_sha256": sha256_file(CRITICAL_PATH),
        "rationale": "沿construction现行AF047至D758迁移；本片段仅以当前D758锚定位，不重做TP。",
        "evidence": [ref_for(CRITICAL_PATH)],
    }
    document = {
        "schema_version": 2,
        "source_critical_sha256": sha256_file(CRITICAL_PATH),
        "input_locks": list(pipeline.M2_EXTERNAL_INPUT_LOCKS),
        "tp_source_migration": tp_migration,
        "prior_snapshot": None,
        "dispositions": groups,
        "notes": "本文件为首388项局部片段；不得解释为全池覆盖或正式接受。",
    }
    with tempfile.TemporaryDirectory(prefix="first388-validation-", dir=JOB) as tmp:
        tmpdir = Path(tmp)
        doc_path = tmpdir / "screening.json"
        source_path = tmpdir / "sources.tsv"
        doc_path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        write_tsv(source_path, source_header, all_sources)
        doc_ref = ref_for(doc_path)
        manifest = {"source_critical_sha256": document["source_critical_sha256"], "screening_evidence": doc_ref}
        original_census = pipeline.m2_external_input_census
        pipeline.m2_external_input_census = lambda _owners: scoped_census
        try:
            scoped_report = pipeline.validate_m2_external_screening(
                manifest,
                document["source_critical_sha256"],
                item_owners=scoped_owners,
                tables=claim_table,
                context_anchors=context_anchors,
                research_sources_path=source_path,
                receipts=None,
            )
        finally:
            pipeline.m2_external_input_census = original_census
        if not scoped_report.get("valid") or not scoped_report.get("complete"):
            raise RuntimeError("standard scoped M2 screening validator rejected fragment: " + " | ".join(scoped_report["errors"][:10]))
        scoped_report["local_inherited_member_count"] = inherited_member_count
        scoped_report["local_inherited_chain_errors"] = inherited_error_count

        full_manifest = manifest
        full_report = pipeline.validate_m2_external_screening(
            full_manifest,
            document["source_critical_sha256"],
            item_owners=item_owners,
            tables=claim_table,
            context_anchors=context_anchors,
            research_sources_path=source_path,
            receipts=None,
        )
    if full_report.get("valid") or full_report.get("complete"):
        raise RuntimeError("fragment unexpectedly passed full-pool M2 validation")
    if not any("M2 screening missing inputs" in error for error in full_report["errors"]):
        raise RuntimeError("full-pool validator failed for an unexpected reason: " + " | ".join(full_report["errors"][:10]))
    return scoped_report, full_report


def main() -> None:
    for path, expected in EXPECTED.items():
        require_hash(path, expected)
    require_hash(PIPELINE_PATH, OBSERVED_LIVE_PIPELINE_SHA256)
    pipeline = load_pipeline()
    map_doc = read_json(MAP_PATH)
    if map_doc.get("format") != "m2-attachment-map-v1" or map_doc.get("status") != "draft_attachment_map; not_formally_accepted":
        raise RuntimeError("attachment map identity/status differs")
    if len(map_doc.get("inputs", [])) != 388 or len({row["nom_id"] for row in map_doc["inputs"]}) != 388:
        raise RuntimeError("first388 input count/identity differs")
    if map_doc.get("mapping_gaps"):
        raise RuntimeError(f"attachment-map declares unresolved mapping gaps: {map_doc['mapping_gaps']}")

    docs, doc_texts_by_key = locked_docs(map_doc)
    all_primary_texts = [
        docs[f"{batch}:{role}"]["text"]
        for batch in CHAIN
        for role in ("producer", "counter", "adjudication")
    ]
    source_map = {row["source_key"]: row for row in map_doc["sources"]}
    if len(source_map) != len(map_doc["sources"]):
        raise RuntimeError("duplicate source_key in locked source mapping")
    for source in map_doc["sources"]:
        if not source.get("c_source_record"):
            raise RuntimeError(f"mapped C source row is absent: {source['source_key']}")
        if not any(str(source["c_source_record"]) in text for text in all_primary_texts):
            raise RuntimeError(f"full mapped C source row is not locatable in P/C/A: {source['source_key']}")

    material_refs = [
        MATERIAL_CHAIN["producer"], MATERIAL_CHAIN["producer_json"],
        MATERIAL_CHAIN["counter"], MATERIAL_CHAIN["adjudication"],
    ]
    material_docs: list[dict[str, str]] = []
    for ref in material_refs:
        require_hash(repo_ref(ref), ref["sha256"])
        material_docs.append(ref)
    material_a_text = repo_ref(MATERIAL_CHAIN["adjudication"]).read_text(encoding="utf-8")
    material_c_text = repo_ref(MATERIAL_CHAIN["counter"]).read_text(encoding="utf-8")
    material_lines = [
        line.rstrip("\r\n")
        for line in material_c_text.splitlines(keepends=True)
        if line.lstrip().startswith("| NOM-000568 ")
    ]
    if len(material_lines) != 1 or "护命器具" not in material_lines[0] and "护命" not in material_lines[0]:
        raise RuntimeError("NOM-000568 material-kind C member row is missing or ambiguous")
    material_override(map_doc["inputs"][next(i for i, row in enumerate(map_doc["inputs"]) if row["nom_id"] == "NOM-000568")], material_a_text)

    headers, candidate_items = read_tsv(ITEMS_PATH)
    if tuple(headers) != tuple(pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]):
        raise RuntimeError("current candidate items schema differs")
    _, candidate_forms = read_tsv(FORMS_PATH)
    current_items = {row["item_id"]: row for row in candidate_items}
    if len(current_items) != len(candidate_items):
        raise RuntimeError("duplicate current candidate item IDs")
    requested_ids = {row["nom_id"] for row in map_doc["inputs"]}
    if not requested_ids <= set(current_items):
        raise RuntimeError(f"current candidate is missing mapped items: {sorted(requested_ids - set(current_items))[:8]}")
    for item_id in requested_ids:
        if current_items[item_id]["research_status"] == "deprecated":
            raise RuntimeError(f"mapped item is not active in current candidate: {item_id}")
        if current_items[item_id]["source_status"] == "source-question":
            raise RuntimeError(f"mapped input has unresolved current source question: {item_id}")

    context_anchors: dict[str, str] = {}
    for manifest_path in (PARAGRAPHS_PATH, PARATEXT_PATH, UNITS_PATH, VOLUMES_PATH):
        add_anchor_manifest(manifest_path, context_anchors)
    anchor_hashes: dict[str, str] = {}
    for item_id in requested_ids:
        anchor = current_items[item_id]["context_anchor"]
        if anchor not in context_anchors:
            raise RuntimeError(f"context anchor missing from critical paragraph/title manifests: {item_id}/{anchor}")
        anchor_hashes[anchor] = sha256_text(context_anchors[anchor])
        if not re.fullmatch(r"[A-F0-9]{64}", anchor_hashes[anchor]):
            raise RuntimeError(f"invalid local anchor hash for {item_id}")

    adopted = [row for row in map_doc["inputs"] if row["c_disposition"] not in {"撤", "撤挂"}]
    excluded = [row for row in map_doc["inputs"] if row["c_disposition"] in {"撤", "撤挂"}]
    if (len(adopted), len(excluded)) != (336, 52):
        raise RuntimeError(f"disposition counts drifted: adopted={len(adopted)}, excluded={len(excluded)}")

    source_rows, source_refs, source_keys_by_item = build_source_rows(
        map_doc, source_map, docs, all_primary_texts, adopted, pipeline
    )
    claim_rows, claims_by_item, source_ids_by_item = build_claims(
        adopted, source_map, source_refs, source_rows, current_items, material_a_text, pipeline
    )
    if len(claim_rows) > ITEM_END - ITEM_START + 1:
        raise RuntimeError(f"claim ID capacity exceeded: {len(claim_rows)}")

    # Make the current source metadata and claim table available to the projection hash.
    source_metadata = {row["source_id"]: row for row in source_rows}
    claims_by_item["__rows__"] = claim_rows
    claims_by_item["__source_metadata__"] = source_metadata  # local-only helper entries
    groups = make_groups(
        map_doc, source_map, current_items, context_anchors, docs,
        claims_by_item, source_ids_by_item, source_keys_by_item,
        pipeline, material_docs,
    )
    del claims_by_item["__rows__"]
    del claims_by_item["__source_metadata__"]

    # Ensure claims and source registry stay in exact projection membership order.
    expected_source_keys = {key for keys in source_keys_by_item.values() for key in keys}
    if set(source_refs) != expected_source_keys or len(source_rows) != len(expected_source_keys):
        raise RuntimeError("source registry membership does not exactly match selected external conclusions")
    if [row["claim_id"] for row in claim_rows] != [f"ZHOR-{n:06d}" for n in range(ITEM_START, ITEM_START + len(claim_rows))]:
        raise RuntimeError("claim ID allocation is not contiguous and unique")
    if len({row["claim_id"] for row in claim_rows}) != len(claim_rows):
        raise RuntimeError("duplicate claim IDs")

    fragment = {
        "schema_version": 2,
        "source_critical_sha256": sha256_file(CRITICAL_PATH),
        "input_locks": list(pipeline.M2_EXTERNAL_INPUT_LOCKS),
        "tp_source_migration": {
            "from_critical_sha256": pipeline.M2_EXTERNAL_TP_CRITICAL,
            "to_critical_sha256": sha256_file(CRITICAL_PATH),
            "rationale": "沿construction现行AF047至D758迁移；片段仅绑定当前D758锚，不重做TP。",
            "evidence": [ref_for(CRITICAL_PATH)],
        },
        "prior_snapshot": None,
        "dispositions": groups,
        "notes": (
            "first388 partial fragment only; contains 388 mapped inputs and does not assert full-pool coverage, "
            "PROJECT acceptance, or formal M2 acceptance. Excluded inputs mean no additional external research "
            "for this adjudicated attachment only, not exhaustive no-source findings."
        ),
    }

    # Use only this job directory for generated output and ephemeral validator inputs.
    PAYLOAD.mkdir(parents=True, exist_ok=True)
    origins_header = list(pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"])
    sources_header = list(pipeline.RESEARCH_SOURCE_HEADER)
    origins_path = PAYLOAD / "chinese-origins.tsv"
    sources_path = PAYLOAD / "sources.tsv"
    dispositions_path = PAYLOAD / "input-dispositions.fragment.json"
    write_tsv(origins_path, origins_header, claim_rows)
    write_tsv(sources_path, sources_header, source_rows)
    dispositions_path.write_text(json.dumps(fragment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    scoped_report, full_report = run_local_standard_validation(
        pipeline, groups, claim_rows, source_rows, current_items, context_anchors, candidate_forms
    )
    # The positive projection currently assumes no name-analysis rows. The main
    # task must merge its actual name table and recompute every member projection.
    if any(member["name_analysis_ids"] for group in groups for member in group.get("inherited_chain", {}).get("members", [])):
        raise RuntimeError("unexpected name-analysis membership in first388 fragment")

    batch_counts = Counter(row["batch"] for row in map_doc["inputs"])
    disposition_counts = Counter(row["c_disposition"] for row in map_doc["inputs"])
    a_hashes = {batch: chain["adjudication"]["sha256"] for batch, chain in CHAIN.items()}
    c_hashes = {batch: chain["counter"]["sha256"] for batch, chain in CHAIN.items()}
    claim_last = ITEM_START + len(claim_rows) - 1
    handoff = f"""# First 388 M2 attachment payload handoff

Generated by [generate_payload.py](../generate_payload.py) from the hash-locked attachment map and the current candidate `items.tsv` / `forms.tsv`. This is a partial construction payload, not a formal merge or acceptance.

## Coverage and IDs

- Input dispositions: {len(groups)} unique items; {len(adopted)} adopted / transferred positive attachments and {len(excluded)} limited withdrawals. Batch counts: `first-positive-four` {batch_counts['first-positive-four']}, `first-remaining-positive` {batch_counts['first-remaining-positive']}. Map disposition counts: {dict(disposition_counts)}.
- Claims: {len(claim_rows)} rows, `ZHOR-{ITEM_START:06d}`–`ZHOR-{claim_last:06d}`. Source registry: {len(source_rows)} rows, `SRC-M2-F388-001`–`SRC-M2-F388-{len(source_rows):03d}`.
- The two transfers are NOM-000679→ZHOR-006144 background and NOM-001061→ZHOR-002697 root-sense background; each receives only its mapped C/A destination, with no identity merge.
- The 52 withdrawn rows state only withdrawal of the current proposed attachment. They do not assert exhaustive source absence. Each is represented separately and has no `inherited_chain`.

## Locked literary chains consumed

- Shared producer P `{P_TASK}`: `{P_REF['path']}` SHA256 `{P_REF['sha256']}`.
- `first-positive-four`: C `01a102e1-3571-7173-96aa-1ccddc453066`, `{CHAIN['first-positive-four']['counter']['path']}` SHA256 `{CHAIN['first-positive-four']['counter']['sha256']}`; A `{MAIN_TASK}`, `{CHAIN['first-positive-four']['adjudication']['path']}` SHA256 `{a_hashes['first-positive-four']}`. The P/C/A hashes and identities are copied from those locked A/C records.
- `first-remaining-positive`: C `01a10303-dfa1-7512-8fe0-fd5bdbc72b36`, `{CHAIN['first-remaining-positive']['counter']['path']}` SHA256 `{CHAIN['first-remaining-positive']['counter']['sha256']}`; A `{MAIN_TASK}`, `{CHAIN['first-remaining-positive']['adjudication']['path']}` SHA256 `{a_hashes['first-remaining-positive']}`. The P/C/A hashes and identities are copied from those locked A/C records.
- NOM-000568 additionally consumes material-kind P `01a103bb-e5a6-7d73-9882-dec9ebf2ce82` (Markdown SHA `{MATERIAL_CHAIN['producer']['sha256']}`, JSON SHA `{MATERIAL_CHAIN['producer_json']['sha256']}`), C `01a103e2-e668-71e3-8837-81bb7afb2d4c` (`{MATERIAL_CHAIN['counter']['path']}`, SHA `{MATERIAL_CHAIN['counter']['sha256']}`), and A `{MAIN_TASK}` (`{MATERIAL_CHAIN['adjudication']['path']}`, SHA `{MATERIAL_CHAIN['adjudication']['sha256']}`). The later A/C difference keeps NOM-000568 as artifact and withdraws the “助冲击问鼎／破关八成／消耗性进阶药剂” claim. S26 remains only bounded 丹药／炼药 background. Current item notes, exact override text and the material C member row are attached to this group.

## Local validation

- Locked-map member row checks: all {len(map_doc['inputs'])} mapped C rows were found exactly once in their designated locked C; all {len(map_doc['sources'])} mapped source rows were found in the locked P/C/A text. The selected source locators and access dates come from those C source records; no web research or access-date refresh was performed.
- Current context anchors: all {len(requested_ids)} item anchors resolve through the generated paragraph/paratext/unit/volume manifests and use the current text/title hash.
- Standard pipeline `_m2_external_inherited_member_projection` hashes were calculated per member with an empty name-analysis list. Local standard `validate_m2_external_screening` scoped fixture: `valid={str(scoped_report['valid']).lower()}`, `complete={str(scoped_report['complete']).lower()}`, `{scoped_report['disposed_inputs']}/{scoped_report['input_total']}` fragment inputs; inherited member chains checked {scoped_report['local_inherited_member_count']}; chain errors {scoped_report['local_inherited_chain_errors']}; automatically detected identity-review groups {len(scoped_report['identity_review_group_ids'])} (existing identity changes remain for main-task PROJECT handling and were not re-researched here).
- Standard full-pool validation of this fragment correctly remains incomplete: `valid={str(full_report['valid']).lower()}`, `complete={str(full_report['complete']).lower()}`; {full_report['disposed_inputs']}/{full_report['input_total']} inputs supplied, {full_report['input_total'] - full_report['disposed_inputs']} omitted. The validator rejects the fragment for those omitted inputs. This is expected and is not represented as a pass.
- Once the main task merges existing `name-analysis` rows, it must populate each member's `name_analysis_ids` and recompute `projection_sha256` with the standard function. This payload makes no name-analysis assertion.
- Claim `evidence_receipt_id` is blank throughout; no historical or new receipt is fabricated. Main-task PROJECT mapping, review, merge, and formal acceptance remain pending.

## Material hashes

- attachment map `{EXPECTED[MAP_PATH]}`
- candidate items `{EXPECTED[ITEMS_PATH]}`; forms `{EXPECTED[FORMS_PATH]}`
- pipeline task lock `{TASK_LOCKED_PIPELINE_SHA256}`; live workspace validator used `{OBSERVED_LIVE_PIPELINE_SHA256}` after a concurrent repository edit (mtime 2026-10-04 09:17:40, outside this job). The current source still exposes schema-2 inheritance and screening validators; this fragment must be revalidated by the main task against the final pipeline before merge.
- current source critical text `{fragment['source_critical_sha256']}`
- generated origins `{sha256_file(origins_path)}`
- generated sources `{sha256_file(sources_path)}`
- generated dispositions `{sha256_file(dispositions_path)}`
"""
    (JOB / "handoff.md").write_text(handoff, encoding="utf-8")

    print(json.dumps({
        "outputs": [str(origins_path), str(sources_path), str(dispositions_path), str(JOB / 'handoff.md')],
        "inputs": len(groups),
        "positive": len(adopted),
        "no_additional_external": len(excluded),
        "claims": len(claim_rows),
        "claim_id_range": [f"ZHOR-{ITEM_START:06d}", f"ZHOR-{claim_last:06d}"],
        "sources": len(source_rows),
        "source_id_range": ["SRC-M2-F388-001", f"SRC-M2-F388-{len(source_rows):03d}"],
        "scoped_standard_valid": scoped_report["valid"],
        "full_pool_valid": full_report["valid"],
        "local_identity_review_groups": len(scoped_report["identity_review_group_ids"]),
        "full_pool_input_total": full_report["input_total"],
        "full_pool_missing_inputs": full_report["input_total"] - full_report["disposed_inputs"],
        "full_pool_errors": full_report["errors"][:2],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
