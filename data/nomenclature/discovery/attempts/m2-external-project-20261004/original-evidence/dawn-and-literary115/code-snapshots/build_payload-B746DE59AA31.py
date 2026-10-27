#!/usr/bin/env python3
"""Rebuild the locked-evidence L115 M2 attachment payload in this job only."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
PIPELINE_PATH = ROOT / "scripts/novel_pipeline.py"
EXPECTED_PIPELINE_SHA = "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294"
if hashlib.sha256(PIPELINE_PATH.read_bytes()).hexdigest().upper() != EXPECTED_PIPELINE_SHA:
    raise RuntimeError("authorized standard pipeline lock changed")
import novel_pipeline as pipeline  # noqa: E402

MAP_REL = "data/nomenclature/discovery/r1-20261004-literary-tp115.attachment-map.json"
MAP_SHA = "34CB53AB990F9FF7D825F2B79561C8A7114185CC880B62FAB195F44E39FB8536"
ITEMS_REL = "build/staging/m2-external-20261004-current-candidate/nomenclature/items.tsv"
ITEMS_SHA = "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF"
FORMS_REL = "build/staging/m2-external-20261004-current-candidate/nomenclature/forms.tsv"
FORMS_SHA = "4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04"
TP_JSON_REL = "build/translation-preparation/tp4-v2/materials-v2.json"
TP_MD_REL = "docs/research/translation-preparation/tp4-materials-v2.md"
CRITICAL_REL = "build/zh-critical.txt"
PARAGRAPHS_REL = "build/manifests/paragraphs.jsonl"
PAYLOAD_DIR = HERE / "payload"

CURRENT_CLAIM_START = 18252
CURRENT_CLAIM_END = 19251
CURRENT_SOURCE_PREFIX = "SRC-M2-L115-"
CURRENT_GROUP_PREFIX = "M2-SCREEN-L115-"

# These exclusions are the per-input A/C decisions. Keys absent from this map
# remain candidates only when the exact member row and A accept their use.
EXCLUDED_KEYS = {
    "TP-005": {"soul:E05"},
    "TP-029": {"soul:E12", "soul:E14"},
    "TP-073": {"soul:E18", "soul:E27"},
    "TP-078": {"soul:E05", "soul:E06", "soul:E07", "soul:E08"},
    "TP-135": {"soul:E19"},
    "TP-222": {"soul:E14", "soul:E21", "soul:E25"},
    "TP-360": {"social:X07d"},
    "TP-364": {"social:X07b", "social:X07d"},
    "TP-412": {"social:X09b", "social:X12", "social:C01", "social:C02", "social:C03"},
    "TP-417": {"social:X09b"},
}

# Direct source rows for positive NOM inputs that have no local source-key token.
EXTRA_KEYS = {
    "NOM-000592": ["lit:尘土"],
    "NOM-002484": ["lit:醍醐灌顶51965"],
    "NOM-002722": ["lit:共产党员网"],
    "NOM-002723": ["lit:凤毛麟角37699"],
    "NOM-002794": ["lit:不贵尺璧而重寸阴20691"],
    "NOM-002879": ["lit:杏花村111074"],
    "NOM-003051": ["lit:栋梁之材49042"],
}

# The locked H chains have no local source-key token. Reuse only the exact
# source members named by the current C/A, preserving their historical locks.
LEGACY_SOURCE_KEYS = {
    "TP-001": [("lit", "H2", "S13")],
    "NOM-001174": [("lit", "H3", "S3"), ("lit", "H3", "S5")],
    "NOM-003283": [("lit", "H1", "W02")],
    "NOM-003285": [("lit", "H3", "S1"), ("lit", "H3", "S2")],
}

# The 令回source map retains a wrong historical link and a withdrawn link.
KEY_URL_FILTER = {
    ("soul", "C21"): ("ID=52846",),
    ("soul", "C19"): ("ID=11036",),
}

SOURCE_LINEAGE = {
    "lit:C01": "institutional",
    "lit:C02": "confucian",
    "lit:C03": "classical",
    "lit:C04": "classical",
    "lit:C05": "classical",
    "lit:C06": "classical",
    "lit:C07": "classical",
    "lit:C08": "classical",
    "lit:C09": "classical",
    "lit:C10": "classical",
    "lit:C11": "daoist-philosophical",
    "lit:S03": "institutional",
    "lit:S04": "modern",
    "lit:S05": "modern",
    "lit:S06": "institutional",
    "lit:S07": "institutional",
    "lit:S08": "institutional",
    "lit:S12": "institutional",
    "lit:S13": "institutional",
    "lit:S15": "institutional",
    "lit:S16": "institutional",
    "lit:S19": "institutional",
    "lit:S22": "classical",
    "lit:雷法": "daoist-religious",
    "lit:包罗15449": "institutional",
    "lit:庇佑17784": "institutional",
    "lit:一叶蔽目，不见泰山149878": "institutional",
    "soul:E01": "institutional",
    "soul:E09": "institutional",
    "soul:E10": "institutional",
    "soul:E15": "institutional",
    "soul:E16": "chinese-buddhist",
    "soul:E17": "institutional",
    "soul:E18": "institutional",
    "soul:E22": "institutional",
    "soul:E26": "institutional",
    "soul:E27": "chinese-buddhist",
    "soul:G": "chinese-buddhist",
    "soul:H": "institutional",
    "soul:I": "daoist-religious",
    "soul:J": "astronomy-calendar",
    "soul:M": "institutional",
    "soul:Q": "institutional",
    "soul:R": "institutional",
    "soul:Y": "daoist-religious",
    "soul:E06": "chinese-buddhist",
    "soul:E07": "daoist-religious",
    "soul:E08": "chinese-buddhist",
    "soul:D": "daoist-philosophical",
    "soul:C天": "institutional",
    "soul:C天意": "institutional",
    "social:C01": "institutional",
    "social:C02": "institutional",
    "social:C03": "institutional",
    "social:C04": "institutional",
    "social:C06": "institutional",
    "social:C07": "institutional",
    "social:C-X01": "institutional",
    "social:F2": "institutional",
    "social:NX19": "institutional",
    "social:S02": "daoist-religious",
    "social:S04": "astronomy-calendar",
    "social:S05": "institutional",
    "social:S10": "institutional",
    "social:S22": "classical",
    "social:X01": "astronomy-calendar",
    "social:X02a": "classical",
    "social:X02b": "institutional",
    "social:X02c": "institutional",
    "social:X03": "folk",
    "social:X04": "confucian",
    "social:X06": "classical",
    "social:X07a": "institutional",
    "social:X07b": "institutional",
    "social:X07c": "institutional",
    "social:X08a": "institutional",
    "social:X08b": "institutional",
    "social:X08c": "institutional",
    "social:X09a": "institutional",
    "social:X10a": "institutional",
    "social:X10b": "institutional",
    "social:X11": "institutional",
    "social:X13": "institutional",
    "social:95990": "institutional",
    "social:T": "institutional",
    "social:ZHOR-006542": "institutional",
}

CLAIM_TYPE_BY_KEY = {
    "lit:C01": "established-sense",
    "lit:C02": "allusion",
    "lit:C03": "allusion",
    "lit:C04": "allusion",
    "lit:C05": "allusion",
    "lit:C06": "allusion",
    "lit:C07": "allusion",
    "lit:C08": "allusion",
    "lit:C09": "historical-sense",
    "lit:C10": "allusion",
    "lit:C11": "established-sense",
    "lit:S22": "allusion",
    "social:S22": "allusion",
    "social:X02a": "historical-sense",
    "social:X04": "historical-sense",
    "social:X06": "allusion",
    "social:S02": "historical-sense",
}

LEGACY_POLICY = {
    ("TP-001", "H2", "S13"): ("established-sense", "daoist-philosophical"),
    ("NOM-001174", "H3", "S3"): ("allusion", "chinese-buddhist"),
    ("NOM-001174", "H3", "S5"): ("established-sense", "institutional"),
    ("NOM-003283", "H1", "W02"): ("allusion", "classical"),
    ("NOM-003285", "H3", "S1"): ("allusion", "chinese-buddhist"),
    ("NOM-003285", "H3", "S2"): ("allusion", "chinese-buddhist"),
}

OLD_CLAIM_KEYS = {"social:ZHOR-006542"}
NON_SOURCE_REUSE_KEYS = {"social:R11", "social:W20"}


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def rel_ref(rel: str) -> dict[str, str]:
    return {"path": rel.replace("\\", "/"), "sha256": sha_file(ROOT / rel)}


def verify_ref(ref: dict[str, str]) -> Path:
    path = ROOT / ref["path"]
    if not path.is_file() or sha_file(path) != ref["sha256"]:
        raise ValueError(f"missing or changed locked file: {ref}")
    return path


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def write_tsv(path: Path, header: tuple[str, ...], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=header, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in header})


def dump_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def current_task_id() -> str:
    events = []
    for line in (HERE / "stdout.jsonl").read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "thread.started":
            events.append(event)
    if len(events) != 1 or not re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", events[0].get("thread_id", "")):
        raise ValueError("job stdout must contain exactly one real thread.started identity")
    return events[0]["thread_id"]


def markdown_links(text: str) -> list[tuple[str, str]]:
    links = [(m.group(1), m.group(2)) for m in re.finditer(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", text)]
    if links:
        return links
    return [("", url.rstrip("，；。")) for url in re.findall(r"https?://[^\s)]+", text)]


def token_pattern(token: str) -> re.Pattern[str]:
    return re.compile(r"(?<![A-Za-z0-9_-])" + re.escape(token) + r"(?![A-Za-z0-9_-])")


def key_segment(lines: list[str], key: str, all_keys: list[str]) -> tuple[str, str, list[tuple[str, str]]] | None:
    pattern = token_pattern(key)
    candidates: list[tuple[int, str, int]] = []
    for line in lines:
        for match in pattern.finditer(line):
            if "http" in line[match.end():]:
                candidates.append((match.start(), line, match.end()))
    candidates.sort(key=lambda row: (row[0], len(row[1])))
    for start, line, end in candidates:
        next_positions = []
        for other in all_keys:
            if other == key:
                continue
            m = token_pattern(other).search(line, end)
            if m:
                next_positions.append(m.start())
        stop = min(next_positions) if next_positions else len(line)
        segment = line[start:stop]
        links = markdown_links(segment)
        if links:
            return line, segment, links
    return None


def extract_old_source_line(text: str, key: str) -> tuple[str, list[tuple[str, str]]] | None:
    pat = token_pattern(key)
    lines = text.splitlines()
    for line in lines:
        if pat.search(line) and "http" in line:
            links = markdown_links(line)
            if links:
                return line, links
    return None


def norm_input_key(item_id: str) -> str:
    return f"item:{item_id}" if item_id.startswith("NOM-") else item_id


def a_input_token(item_id: str) -> str:
    return item_id.split("-", 1)[1] if item_id.startswith("NOM-") else item_id


def extract_a_excerpt(text: str, item_id: str, disposition: str) -> str:
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
    if item_id.startswith("TP-"):
        number = int(item_id.split("-")[1])
        pattern = re.compile(r"(?<![A-Za-z0-9])TP-?0*" + str(number) + r"(?![0-9])")
    else:
        number = int(item_id.split("-")[1])
        pattern = re.compile(r"(?<![0-9])" + str(number) + r"(?![0-9])")
    candidates = [p for p in paragraphs if pattern.search(p) and not p.startswith("|")]
    if candidates:
        # Prefer a local decision paragraph over a scope inventory list.
        candidates.sort(key=lambda p: ("## " in p, len(p)), reverse=True)
        return candidates[0]
    for line in text.splitlines():
        if line.startswith("|") and pattern.search(line):
            return line
    first = paragraphs[0]
    if not first:
        raise ValueError(f"no exact A disposition excerpt for {item_id}")
    return first


def p_input_excerpt(text: str, item_id: str) -> str:
    lines = text.splitlines()
    pat = token_pattern(item_id)
    candidates = [line.strip() for line in lines if pat.search(line)]
    if not candidates:
        raise ValueError(f"input {item_id} is absent from its locked P")
    table_rows = [line for line in candidates if line.startswith("|")]
    return table_rows[0] if table_rows else candidates[0]


def source_classification(url: str, label: str, raw_line: str, base_sources: list[dict[str, str]]) -> dict[str, str]:
    matches = [
        row for row in base_sources
        if row.get("locator") and (url.startswith(row["locator"].rstrip("/")) or row["locator"].rstrip("/") == url.rstrip("/"))
    ]
    if matches:
        base = max(matches, key=lambda row: len(row["locator"]))
        return {
            "tier": base["tier"], "language": "zh", "source_kind": base["source_kind"],
            "authority_level": base["authority_level"],
            "title": label or base["title"], "publisher_or_owner": base["publisher_or_owner"],
        }
    host = (urlparse(url).hostname or "").lower()
    if host in {"dict.revised.moe.edu.tw", "dict.concised.moe.edu.tw", "dict.idioms.moe.edu.tw", "dict.variants.moe.edu.tw", "pedia.cloud.edu.tw"}:
        edition = "国语辞典简编本" if host == "dict.concised.moe.edu.tw" else ("异体字字典" if host == "dict.variants.moe.edu.tw" else ("成语典" if host == "dict.idioms.moe.edu.tw" else ("教育百科" if host == "pedia.cloud.edu.tw" else "重编国语辞典修订本")))
        return {"tier": "authoritative-reference", "language": "zh", "source_kind": "dictionary", "authority_level": "institutional", "title": label or edition, "publisher_or_owner": f"台湾教育部《{edition}》"}
    if host == "zh.wikisource.org" or host == "ctext.org":
        return {"tier": "primary-source", "language": "zh", "source_kind": "classical-text", "authority_level": "primary", "title": label or "中文古典文本转录", "publisher_or_owner": "中文原典电子转录页面"}
    if host == "buddhism.lib.ntu.edu.tw":
        return {"tier": "primary-source", "language": "zh", "source_kind": "classical-text", "authority_level": "institutional", "title": label or "佛典电子书", "publisher_or_owner": "台湾大学佛学数字图书馆（托管CBETA文件）"}
    if host == "bible.com":
        return {"tier": "primary-source", "language": "zh", "source_kind": "scripture-edition", "authority_level": "primary", "title": label or "中文和合本经文页", "publisher_or_owner": "YouVersion（新标点和合本，神版）"}
    if host == "zh.daoinfo.org":
        return {"tier": "authoritative-reference", "language": "zh", "source_kind": "institutional-reference", "authority_level": "institutional", "title": label or "道教文化中心资料库", "publisher_or_owner": "蓬瀛仙馆道教文化资料库"}
    if host == "yllhj.beijing.gov.cn":
        return {"tier": "authoritative-reference", "language": "zh", "source_kind": "institutional-reference", "authority_level": "institutional", "title": label or "北京市园林绿化局中文页面", "publisher_or_owner": "北京市园林绿化局"}
    if host == "bwg.shou.edu.cn":
        return {"tier": "authoritative-reference", "language": "zh", "source_kind": "institutional-reference", "authority_level": "institutional", "title": label or "高校博物馆中文说明", "publisher_or_owner": "上海海洋大学博物馆"}
    if host == "fuwu.12371.cn":
        return {"tier": "authoritative-reference", "language": "zh", "source_kind": "institutional-reference", "authority_level": "institutional", "title": label or "共产党员网页面", "publisher_or_owner": "载于共产党员网；页面标注来源为人民网"}
    if host == "glossaries.dila.edu.tw":
        return {"tier": "authoritative-reference", "language": "zh", "source_kind": "dictionary", "authority_level": "institutional", "title": label or "DILA佛教词汇条目", "publisher_or_owner": "DILA佛教词汇数据库页面"}
    if host == "raw.githubusercontent.com" and "/cbeta-org/xml-p5/" in url:
        return {"tier": "primary-source", "language": "zh", "source_kind": "classical-text", "authority_level": "primary", "title": label or "CBETA XML转录", "publisher_or_owner": "CBETA XML公开仓库（本链接未据以主张校勘本身份）"}
    if host == "www.shidianguji.com":
        return {"tier": "primary-source", "language": "zh", "source_kind": "classical-text", "authority_level": "primary", "title": label or "古籍转录页面", "publisher_or_owner": "识典古籍网站转录；锁C未核所据底本，不作校勘本依据"}
    if host == "www.chinesethought.cn":
        return {"tier": "authoritative-reference", "language": "zh", "source_kind": "institutional-reference", "authority_level": "institutional", "title": label or "中国思想网页面", "publisher_or_owner": "中国思想网中文页面（仅按锁C所读内容使用）"}
    if host == "www.fodizi.tw":
        return {"tier": "authoritative-reference", "language": "zh", "source_kind": "dictionary", "authority_level": "institutional", "title": label or "佛学辞典网络条目", "publisher_or_owner": "佛弟子文库"}
    raise ValueError(f"no evidence-based source classification for {url}; inspect its locked source row")


def access_date(raw_line: str, namespace: str, *, fallback: str = "2026-10-04") -> str:
    # New pages opened in the current C are dated 2026-10-04. Explicit older
    # dates are retained only when the locked source says it was inherited and
    # not reopened during this review.
    if re.search(r"(?:不称今日重访|未重访|本C继承|沿前段有效P/C/A限义)", raw_line):
        m = re.search(r"(?:原访问|原访|访问)(?:日)?\s*(?:2026-)?(08-[0-9]{2})", raw_line)
        if m:
            return "2026-" + m.group(1)
        if "08-28" in raw_line:
            return "2026-08-28"
        if "08-10" in raw_line:
            return "2026-08-10"
    return fallback


def claim_policy(item_id: str, source_key: str, label: str, url: str) -> tuple[str, str]:
    if source_key in SOURCE_LINEAGE:
        lineage = SOURCE_LINEAGE[source_key]
    elif source_key.startswith("H3:"):
        lineage = LEGACY_POLICY[(item_id, "H3", source_key.split(":", 1)[1])][1]
    elif source_key.startswith("H1:"):
        lineage = LEGACY_POLICY[(item_id, "H1", source_key.split(":", 1)[1])][1]
    elif source_key.startswith("H2:"):
        lineage = LEGACY_POLICY[(item_id, "H2", source_key.split(":", 1)[1])][1]
    elif item_id == "NOM-000592":
        lineage = "other-external-upstream"
    else:
        lineage = "institutional"
    if source_key in CLAIM_TYPE_BY_KEY:
        claim_type = CLAIM_TYPE_BY_KEY[source_key]
    elif source_key.startswith("H3:") or source_key.startswith("H1:"):
        claim_type = LEGACY_POLICY[(item_id, source_key.split(":", 1)[1], source_key.rsplit(":", 1)[1])][0]
    elif source_key.startswith("H2:"):
        claim_type = LEGACY_POLICY[(item_id, "H2", source_key.rsplit(":", 1)[1])][0]
    elif "wikisource.org" in url or "buddhism.lib.ntu.edu.tw" in url:
        claim_type = "allusion"
    else:
        claim_type = "established-sense"
    if claim_type == "novel-sense" or lineage == "uncertain":
        raise ValueError(f"invalid positive source policy for {item_id}/{source_key}")
    return claim_type, lineage


def local_disposition_mode(disposition: str) -> str:
    if disposition in {"limited_external", "limited_preserve", "limited_modify"}:
        return "reuse"
    return "no-additional-external"


def selected_keys(row: dict[str, object]) -> list[str]:
    if local_disposition_mode(str(row["adjudicated_disposition"])) != "reuse":
        return []
    result = [key for key in row.get("source_keys", []) if key not in EXCLUDED_KEYS.get(str(row["id"]), set())]
    for key in EXTRA_KEYS.get(str(row["id"]), []):
        if key not in result:
            result.append(key)
    return result


def parse_legacy_refs(map_obj: dict[str, object], item_id: str) -> list[dict[str, str]]:
    wanted = {entry[1] for entry in LEGACY_SOURCE_KEYS.get(item_id, [])}
    if item_id == "NOM-003060":
        wanted.add("H4")
    refs: list[dict[str, str]] = []
    lit_refs = map_obj["source_registry"]["lit"]["inherited_chain_refs"]
    for entry in lit_refs:
        if entry.get("key") in wanted:
            refs.append({"path": entry["file"], "sha256": entry["sha256"]})
            if entry.get("counter_review_file"):
                refs.append({"path": entry["counter_review_file"], "sha256": entry["counter_review_sha256"]})
    # TP-267's source history names these two exact previously adjudicated scopes.
    if item_id == "TP-267":
        social_refs = map_obj["source_registry"]["social"]["inherited_chain_refs"]
        for entry in social_refs:
            loc = entry.get("locator", "")
            if "Q/G问题" in loc or "W20／1134" in loc:
                refs.append({"path": entry["file"], "sha256": entry["sha256"]})
                if entry.get("counter_review_file"):
                    refs.append({"path": entry["counter_review_file"], "sha256": entry["counter_review_sha256"]})
    if item_id in {"TP-037", "TP-104", "TP-191"}:
        for entry in map_obj["source_registry"]["social"]["inherited_chain_refs"]:
            if "ZHOR-006542祭祀" in entry.get("locator", ""):
                refs.append({"path": entry["file"], "sha256": entry["sha256"]})
                if entry.get("counter_review_file"):
                    refs.append({"path": entry["counter_review_file"], "sha256": entry["counter_review_sha256"]})
    dedup: OrderedDict[tuple[str, str], dict[str, str]] = OrderedDict()
    for ref in refs:
        dedup[(ref["path"], ref["sha256"])] = ref
    return list(dedup.values())


def resolve_old_claim_source(root_origins: list[dict[str, str]], base_sources: list[dict[str, str]], item_id: str, source_key: str, current_row: dict[str, object], old_docs: dict[str, str]) -> list[dict[str, object]]:
    claim_id = source_key.split(":", 1)[1]
    old = next((row for row in root_origins if row["claim_id"] == claim_id and row["status"] == "supported"), None)
    if old is None:
        if claim_id != "ZHOR-006542" or "ZHOR-006542" not in old_docs:
            raise ValueError(f"referenced prior external claim is absent or unsupported: {claim_id}")
        locked_source_rows = [line for line in old_docs["ZHOR-006542"].splitlines() if line.startswith("| ZHOR-006542 |")]
        if len(locked_source_rows) != 1:
            raise ValueError("ZHOR-006542 inherited source qualification row is missing or duplicated")
        raw = locked_source_rows[0]
        urls = re.findall(r"https://[^\s|]+", raw)
        date = re.search(r"2026-08-[0-9]{2}", raw)
        old_source = next((row for row in base_sources if row["source_id"] == "SRC-MOE-REVISED"), None)
        if not urls or old_source is None or date is None:
            raise ValueError("ZHOR-006542 source URL, source metadata or original access date is not bound")
        raw += "；沿当前本行C/A限义：" + str(current_row["counter_review_row_verbatim"])
        return [{
            "key": source_key, "url": urls[0], "label": old_source["title"], "raw_line": raw,
            "accessed_at": date.group(0), "claim_type": "established-sense", "lineage": "institutional",
            "classification": {
                "tier": old_source["tier"], "language": "zh", "source_kind": old_source["source_kind"],
                "authority_level": old_source["authority_level"], "title": old_source["title"],
                "publisher_or_owner": old_source["publisher_or_owner"],
            },
        }]
    old_source = next((row for row in base_sources if row["source_id"] == old["source_id"]), None)
    if old_source is None:
        raise ValueError(f"prior claim source metadata missing: {old['source_id']}")
    locator = old["locator"].split(" | ", 1)[0].strip()
    if not locator.startswith("https://"):
        locator = old_source["locator"]
    raw = "旧锁claim " + claim_id + "；" + old["evidence_excerpt_or_fact"] + "；限定沿本行C/A：" + str(current_row["counter_review_row_verbatim"])
    return [{
        "key": source_key, "url": locator, "label": old_source["title"], "raw_line": raw,
        "accessed_at": old["accessed_at"], "claim_type": "established-sense", "lineage": "institutional",
        "classification": {
            "tier": old_source["tier"], "language": "zh", "source_kind": old_source["source_kind"],
            "authority_level": old_source["authority_level"], "title": old_source["title"],
            "publisher_or_owner": old_source["publisher_or_owner"],
        },
    }]


def resolve_sources(
    map_obj: dict[str, object], row: dict[str, object], source_lines: dict[str, list[str]],
    all_keynames: dict[str, list[str]], base_sources: list[dict[str, str]], root_origins: list[dict[str, str]],
    old_docs: dict[str, str], counter_review_text: str,
) -> tuple[list[dict[str, object]], list[str]]:
    item_id = str(row["id"])
    resolved: list[dict[str, object]] = []
    rejected: list[str] = []
    keys = selected_keys(row)
    rejected.extend(key for key in row.get("source_keys", []) if key not in keys)
    for namespaced in keys:
        namespace, key = namespaced.split(":", 1)
        if namespaced in NON_SOURCE_REUSE_KEYS:
            rejected.append(namespaced)
            continue
        if namespaced in OLD_CLAIM_KEYS:
            resolved.extend(resolve_old_claim_source(root_origins, base_sources, item_id, namespaced, row, old_docs))
            continue
        alias = key
        if (namespace, key) == ("soul", "E01"):
            alias = "H"
        if namespace == "soul" and key in {"C天", "C天意"}:
            # The locked C combines two dictionary labels in one row. Keep
            # each input's exact requested label instead of slicing away the
            # shared links at the next key token.
            rows = [line for line in source_lines[namespace] if line.startswith("| C天、C天意／E21、E25定点补证 |")]
            if len(rows) != 1:
                raise ValueError(f"missing unique combined C天/C天意 qualification row for {item_id}")
            raw_line = rows[0]
            labels = {"C天": "天2710", "C天意": "天意53376"}
            links = [(label, url) for label, url in markdown_links(raw_line) if label.startswith(labels[key])]
            result = (raw_line, raw_line, links) if links else None
        elif namespace == "soul" and key == "D":
            # D's two classical links are a previously checked, bounded
            # semantic family. The C row explicitly carries their 2026-08-28
            # access date and says this review did not reopen the texts.
            rows = [line for line in source_lines[namespace] if line.startswith("| D／E03-F13、E25旧道论 |")]
            if len(rows) != 1:
                raise ValueError(f"missing unique D source-chain qualification row for {item_id}")
            raw_line = rows[0]
            links = markdown_links(raw_line)
            result = (raw_line, raw_line, links) if links else None
        else:
            result = key_segment(source_lines[namespace], alias, all_keynames[namespace])
        if result is None:
            # Some inherited tags point to a reviewed source chain rather than
            # a new source row. The direct, positive member sources remain in
            # the same input's other keys and the full old chain is attached.
            if namespaced in {"social:R11", "social:W20"}:
                rejected.append(namespaced)
                continue
            raise ValueError(f"no exact locked source row for {item_id}/{namespaced}")
        raw_line, segment, links = result
        include = KEY_URL_FILTER.get((namespace, key))
        if include:
            links = [(label, url) for label, url in links if any(marker in url for marker in include)]
            if not links:
                raise ValueError(f"source filter selected no correct URL for {item_id}/{namespaced}")
        for label, url in links:
            classification = source_classification(url, label, raw_line, base_sources)
            claim_type, lineage = claim_policy(item_id, namespaced, label, url)
            accessed = "2026-08-28" if namespace == "soul" and key == "D" else access_date(raw_line, namespace)
            resolved.append({
                "key": namespaced, "url": url, "label": label, "raw_line": raw_line,
                "accessed_at": accessed, "claim_type": claim_type,
                "lineage": lineage, "classification": classification,
            })
    for namespace, chain, key in LEGACY_SOURCE_KEYS.get(item_id, []):
        search_text = old_docs[chain]
        found = extract_old_source_line(search_text, key)
        if found is None:
            # H2's A summary identifies S13, while the exact keyed source row
            # lives in the locked preceding C artifact when available.
            ref = next((x for x in map_obj["source_registry"][namespace]["inherited_chain_refs"] if x.get("key") == chain), None)
            if ref and ref.get("counter_review_file"):
                search_text = (ROOT / ref["counter_review_file"]).read_text(encoding="utf-8")
                found = extract_old_source_line(search_text, key)
        if found is None:
            raise ValueError(f"legacy source row {chain}/{key} is not in its locked old chain for {item_id}")
        raw_line, links = found
        for label, url in links:
            ctype, lineage = LEGACY_POLICY[(item_id, chain, key)]
            classification = source_classification(url, label, raw_line, base_sources)
            # Exact prior access dates are retained for H chains unless the
            # locked H adjudication itself records a later access.
            date = "2026-10-04" if "2026-10-04" in raw_line or chain in {"H1", "H2", "H3"} else access_date(raw_line, namespace)
            resolved.append({
                "key": f"{chain}:{key}", "url": url, "label": label, "raw_line": raw_line,
                "accessed_at": date, "claim_type": ctype, "lineage": lineage,
                "classification": classification,
            })
    if item_id == "NOM-003284":
        # The locked A accepts C07's corrected source check, not P's stale
        # ctext locator. Bind only the exact C07 row and its live Wikisource
        # target; keep the verse comparison separate from authorial intent.
        source_lines_c = [line for line in counter_review_text.splitlines() if line.startswith("| C07：")]
        if len(source_lines_c) != 1:
            raise ValueError("NOM-003284 requires exactly one locked C07 source qualification row")
        raw_line = source_lines_c[0]
        links = markdown_links(raw_line)
        if len(links) != 1:
            raise ValueError("NOM-003284 C07 source row must expose one exact source locator")
        label, url = links[0]
        ctype, lineage = claim_policy(item_id, "lit:C07", label, url)
        resolved.append({
            "key": "lit:C07", "url": url, "label": label, "raw_line": raw_line,
            "accessed_at": access_date(raw_line, "lit"), "claim_type": ctype,
            "lineage": lineage, "classification": source_classification(url, label, raw_line, base_sources),
        })
    # De-duplicate multiple aliases that resolve to the same actual page.
    unique: OrderedDict[tuple[str, str], dict[str, object]] = OrderedDict()
    for spec in resolved:
        unique[(str(spec["url"]), str(spec["accessed_at"]))] = spec
    return list(unique.values()), rejected


def source_row_from_requests(source_id: str, requests: list[dict[str, object]]) -> dict[str, str]:
    first = requests[0]
    c = first["classification"]
    qualifications = list(dict.fromkeys(str(x["raw_line"]) for x in requests))
    keys = list(dict.fromkeys(str(x["key"]) for x in requests))
    title = str(c["title"])
    allowed = "\n".join(qualifications)
    notes = (
        "当前L115来源登记；锁C来源标签：" + "、".join(keys) +
        "。URL及限定逐行取自本批实际锁稿；该登记不宣称同行评审、校勘本、最早出处或直接借用。"
    )
    return {
        "source_id": source_id, "tier": str(c["tier"]), "language": "zh",
        "source_kind": str(c["source_kind"]), "authority_level": str(c["authority_level"]),
        "title": title, "publisher_or_owner": str(c["publisher_or_owner"]),
        "locator": str(first["url"]), "accessed_at": str(first["accessed_at"]),
        "allowed_use": allowed, "notes": notes,
    }


def source_request_key(spec: dict[str, object]) -> tuple[str, str, str, str, str]:
    c = spec["classification"]
    return (
        str(spec["url"]), str(spec["accessed_at"]), str(c["tier"]),
        str(c["source_kind"]), str(c["authority_level"]),
    )


def exact_line_scope(text: str, row: str, artifact_ref: dict[str, str]) -> dict[str, object]:
    lines = text.splitlines(keepends=True)
    matches = [i for i, line in enumerate(lines) if line.rstrip("\n") == row]
    if len(matches) != 1:
        raise ValueError(f"C member row must have exactly one locked occurrence: {row[:90]} / {len(matches)}")
    line = lines[matches[0]]
    return {
        "artifact": artifact_ref, "start_line": matches[0] + 1,
        "end_line": matches[0] + 1, "sha256": sha_bytes(line.encode("utf-8")),
    }


def evidence_ref_map(map_obj: dict[str, object]) -> dict[str, str]:
    refs = [
        {"path": MAP_REL, "sha256": MAP_SHA},
        {"path": ITEMS_REL, "sha256": ITEMS_SHA},
        {"path": FORMS_REL, "sha256": FORMS_SHA},
        {"path": TP_JSON_REL, "sha256": sha_file(ROOT / TP_JSON_REL)},
        {"path": TP_MD_REL, "sha256": map_obj["locks"]["tp_materials"]["sha256"]},
        {"path": CRITICAL_REL, "sha256": map_obj["locks"]["chinese_critical_text"]["sha256"]},
        {"path": PARAGRAPHS_REL, "sha256": map_obj["locks"]["paragraph_manifest"]["sha256"]},
    ]
    migration = ROOT / "data/nomenclature/discovery/r1-20261003-tp-current-source-consumption.producer.md"
    if migration.is_file():
        refs.append({"path": migration.relative_to(ROOT).as_posix(), "sha256": sha_file(migration)})
    for ref in refs:
        verify_ref(ref)
    return {ref["path"]: ref["sha256"] for ref in refs}


def current_contexts(map_obj: dict[str, object]) -> tuple[dict[str, dict[str, str]], dict[str, dict[str, object]], dict[str, dict[str, object]], dict[str, dict[str, str]], dict[str, str]]:
    items = {row["item_id"]: row for row in load_tsv(ROOT / ITEMS_REL)}
    tp = json.loads((ROOT / TP_JSON_REL).read_text(encoding="utf-8"))
    tp_entries = {row["id"]: row for row in tp["entries"]}
    paragraphs = {
        row["paragraph_id"]: row["zh_critical"]
        for row in (json.loads(line) for line in (ROOT / PARAGRAPHS_REL).read_text(encoding="utf-8").splitlines())
        if row.get("paragraph_id") and row.get("zh_critical") is not None
    }
    # Heading anchors are in the generated critical corpus structure, not in
    # the paragraph manifest. Derive those exact current strings once through
    # the locked standard segmenter, alongside the manifest-backed paragraphs.
    corpus = pipeline._current_corpus_for_assembly()[4]
    paragraphs.update({f"{v.volume_id}#heading": v.heading_critical for v in corpus.volumes})
    paragraphs.update({f"{u.source_unit_id}#heading": u.heading_critical for u in corpus.units})
    current_names = load_tsv(ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature/name-analysis.tsv")
    relevant_ids = {str(row["id"]) for row in map_obj["inputs"] if str(row["id"]).startswith("NOM-")}
    current_names = [row for row in current_names if row["item_id"] in relevant_ids and row["status"] in {"reviewed", "approved"}]
    item_owners = {item_id: items[item_id] for item_id in relevant_ids}
    input_anchors: dict[str, dict[str, str]] = {}
    for row in map_obj["inputs"]:
        item_id = str(row["id"])
        if item_id.startswith("NOM-"):
            anchor = items[item_id]["context_anchor"]
        else:
            anchor = pipeline.m2_external_tp_anchor(tp_entries[item_id])
        if anchor not in paragraphs:
            raise ValueError(f"current anchor missing from locked paragraph manifest: {item_id}/{anchor}")
        input_anchors[item_id] = {"anchor": anchor, "sha256": pipeline.sha256_text(paragraphs[anchor])}
    return item_owners, tp_entries, {row["name_analysis_id"]: row for row in current_names}, input_anchors, paragraphs


def source_registry_lines(map_obj: dict[str, object]) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    lines = {namespace: registry["verbatim_source_records"] for namespace, registry in map_obj["source_registry"].items()}
    keynames: dict[str, list[str]] = {ns: [] for ns in lines}
    for row in map_obj["inputs"]:
        for item in row.get("source_keys", []):
            namespace, key = item.split(":", 1)
            if key not in keynames[namespace]:
                keynames[namespace].append(key)
    for namespace, keys in keynames.items():
        # Long keys are tested first, preventing a short token from taking a
        # source row belonging to a more specific label.
        keynames[namespace] = sorted(keys, key=len, reverse=True)
    return lines, keynames


def locked_batch_docs(map_obj: dict[str, object]) -> tuple[dict[str, dict[str, object]], dict[str, dict[str, str]]]:
    docs: dict[str, dict[str, object]] = {}
    ref_lookup: dict[str, dict[str, str]] = {}
    for batch, lock in map_obj["locks"]["batches"].items():
        p = lock["producer_lock_as_cited_in_C_A_not_reread"]
        c = lock["counter_review"]
        a = lock["adjudication"]
        refs = {
            "producer": {"path": p["file"], "sha256": p["sha256"]},
            "counter_review": {"path": c["file"], "sha256": c["sha256"]},
            "adjudication": {"path": a["file"], "sha256": a["sha256"]},
        }
        texts = {}
        for role, ref in refs.items():
            path = verify_ref(ref)
            texts[role] = path.read_text(encoding="utf-8")
        p_id = p["task_id"]
        c_id = c["task_id"]
        a_id = a["task_id"]
        if len({p_id, c_id, a_id}) != 3:
            raise ValueError(f"P/C/A task IDs are not distinct in {batch}")
        if p["sha256"] not in texts["counter_review"].upper() or c["sha256"] not in texts["adjudication"].upper():
            raise ValueError(f"P/C/A output hash linkage missing in {batch}")
        if p_id not in texts["counter_review"] or p_id not in texts["adjudication"] or c_id not in texts["adjudication"] or a_id not in texts["adjudication"]:
            raise ValueError(f"P/C/A task identity linkage missing in {batch}")
        docs[batch] = {"refs": refs, "texts": texts, "ids": {"producer": p_id, "counter_review": c_id, "adjudication": a_id}}
        for ref in refs.values():
            ref_lookup[ref["path"]] = ref
    return docs, ref_lookup


def legacy_docs_for(map_obj: dict[str, object], rows: list[dict[str, object]]) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
    refs_needed: OrderedDict[tuple[str, str], dict[str, str]] = OrderedDict()
    for row in rows:
        for ref in parse_legacy_refs(map_obj, str(row["id"])):
            refs_needed[(ref["path"], ref["sha256"])] = ref
    texts: dict[str, str] = {}
    refs: dict[str, dict[str, str]] = {}
    for (path, digest), ref in refs_needed.items():
        texts[path] = verify_ref(ref).read_text(encoding="utf-8")
        refs[path] = ref
    by_chain: dict[str, str] = {}
    lit_ref = {entry.get("key"): entry for entry in map_obj["source_registry"]["lit"]["inherited_chain_refs"] if entry.get("key")}
    for item_id, keys in LEGACY_SOURCE_KEYS.items():
        for _, chain, _ in keys:
            entry = lit_ref[chain]
            by_chain[chain] = texts[entry["file"]]
            if chain == "H1" and entry.get("counter_review_file"):
                by_chain[chain] = texts[entry["counter_review_file"]]
            if chain == "H3" and entry.get("counter_review_file"):
                by_chain[chain] = texts[entry["counter_review_file"]]
            if chain == "H2" and not extract_old_source_line(by_chain[chain], "S13") and entry.get("counter_review_file"):
                by_chain[chain] = verify_ref({"path": entry["counter_review_file"], "sha256": entry["counter_review_sha256"]}).read_text(encoding="utf-8")
    social_source = next((entry for entry in map_obj["source_registry"]["social"]["inherited_chain_refs"]
                          if "ZHOR-006542祭祀" in entry.get("locator", "")), None)
    if social_source and social_source.get("counter_review_file") in texts:
        by_chain["ZHOR-006542"] = texts[social_source["counter_review_file"]]
    return by_chain, refs


def source_ref_attachments(map_obj: dict[str, object], item_id: str, extra_refs: dict[str, dict[str, str]]) -> list[dict[str, str]]:
    refs = list(parse_legacy_refs(map_obj, item_id))
    for ref in refs:
        verify_ref(ref)
    # Keep all matching lock references even when they are context only; the
    # chain's attachments are later restricted to hash-linked descendants.
    return refs


def linked_attachments(root_refs: dict[str, dict[str, str]], root_texts: dict[tuple[str, str], str], candidates: list[dict[str, str]]) -> list[dict[str, object]]:
    remaining = OrderedDict(((ref["path"], ref["sha256"]), ref) for ref in candidates)
    known_texts = dict(root_texts)
    attachments: list[dict[str, object]] = []
    while remaining:
        progressed = False
        for key, ref in list(remaining.items()):
            child_sha = ref["sha256"]
            parent = next((pkey for pkey, ptext in known_texts.items() if re.search(r"(?<![A-F0-9])" + child_sha + r"(?![A-F0-9])", ptext.upper())), None)
            if parent is None:
                continue
            if key in known_texts:
                del remaining[key]
                progressed = True
                continue
            text = verify_ref(ref).read_text(encoding="utf-8")
            attachments.append({"artifact": ref, "locked_by": {"path": parent[0], "sha256": parent[1]}})
            known_texts[key] = text
            del remaining[key]
            progressed = True
        if not progressed:
            break
    return attachments


def render_local_anchor(anchor: str, paragraphs: dict[str, str]) -> str:
    return paragraphs[anchor]


def build() -> dict[str, object]:
    task_id = current_task_id()
    map_ref = {"path": MAP_REL, "sha256": MAP_SHA}
    verify_ref(map_ref)
    if sha_file(ROOT / ITEMS_REL) != ITEMS_SHA or sha_file(ROOT / FORMS_REL) != FORMS_SHA:
        raise ValueError("current candidate items/forms hashes differ from the task locks")
    map_obj = json.loads((ROOT / MAP_REL).read_text(encoding="utf-8"))
    if map_obj["scope"]["member_sum"] != 115 or len(map_obj["inputs"]) != 115 or len({x["id"] for x in map_obj["inputs"]}) != 115:
        raise ValueError("map scope or actual unique input count differs from L115")
    expected_sources = evidence_ref_map(map_obj)
    batch_docs, _ = locked_batch_docs(map_obj)
    source_lines, keynames = source_registry_lines(map_obj)
    item_owners, tp_entries, relevant_names, input_anchors, paragraphs = current_contexts(map_obj)
    base_sources = load_tsv(ROOT / "data/research/sources.tsv")
    root_origins = load_tsv(ROOT / "data/nomenclature/chinese-origins.tsv")
    legacy_source_docs, legacy_evidence_refs = legacy_docs_for(map_obj, map_obj["inputs"])

    source_entries: OrderedDict[tuple[str, str, str, str, str], list[dict[str, object]]] = OrderedDict()
    input_sources: dict[str, list[dict[str, object]]] = {}
    input_rejected: dict[str, list[str]] = {}
    for row in map_obj["inputs"]:
        item_id = str(row["id"])
        resolved, rejected = resolve_sources(map_obj, row, source_lines, keynames, base_sources, root_origins, legacy_source_docs, batch_docs[str(row["batch"])]["texts"]["counter_review"])
        if local_disposition_mode(str(row["adjudicated_disposition"])) == "reuse" and not resolved:
            raise ValueError(f"positive input has no adopted qualified source claim: {item_id}")
        input_sources[item_id] = resolved
        input_rejected[item_id] = list(dict.fromkeys(rejected))
        for spec in resolved:
            source_entries.setdefault(source_request_key(spec), []).append(spec)

    source_ids: dict[tuple[str, str, str, str, str], str] = {}
    source_rows: list[dict[str, str]] = []
    for idx, (key, requests) in enumerate(source_entries.items(), 1):
        source_id = f"{CURRENT_SOURCE_PREFIX}{idx:03d}"
        source_ids[key] = source_id
        source_rows.append(source_row_from_requests(source_id, requests))

    claim_rows: list[dict[str, str]] = []
    groups: list[dict[str, object]] = []
    batch_group_summary: dict[str, dict[str, int]] = {}
    claim_counter = CURRENT_CLAIM_START
    root_ref_texts: dict[tuple[str, str], str] = {}
    common_ref_values = [
        {"path": path, "sha256": digest} for path, digest in expected_sources.items()
    ]

    source_by_id = {row["source_id"]: row for row in source_rows}
    for index, row in enumerate(map_obj["inputs"], 1):
        item_id = str(row["id"])
        batch = str(row["batch"])
        docs = batch_docs[batch]
        refs = docs["refs"]
        texts = docs["texts"]
        root_ref_texts = {(ref["path"], ref["sha256"]): texts[role] for role, ref in refs.items()}
        anchor_ref = input_anchors[item_id]
        input_key = norm_input_key(item_id)
        is_item = item_id.startswith("NOM-")
        owner = item_owners.get(item_id) if is_item else None
        tp_entry = tp_entries.get(item_id) if not is_item else None
        anchor_text = render_local_anchor(anchor_ref["anchor"], paragraphs)
        p_excerpt = p_input_excerpt(texts["producer"], item_id)
        a_excerpt = extract_a_excerpt(texts["adjudication"], item_id, str(row["adjudicated_disposition"]))
        c_excerpt = str(row["counter_review_row_verbatim"])
        c_scope = exact_line_scope(texts["counter_review"], c_excerpt, refs["counter_review"])
        mode = local_disposition_mode(str(row["adjudicated_disposition"]))
        group_id = f"{CURRENT_GROUP_PREFIX}{index:04d}"
        selected_specs = input_sources[item_id]
        required_claim_ids: list[str] = []
        external_claims: list[dict[str, str]] = []
        member_claim_ids: list[str] = []

        for spec in selected_specs:
            sid = source_ids[source_request_key(spec)]
            source_row = source_by_id[sid]
            source_key = str(spec["key"])
            fact = (
                "当前锁C来源资格行：" + str(spec["raw_line"]) +
                "\n当前成员反审行：" + c_excerpt +
                "\n本书当前锚文本：" + anchor_text
            )
            local_use = c_excerpt
            if row.get("tp_downstream_non_nomenclature_expression_limits"):
                local_use += "\nTP后续表达限制：" + str(row["tp_downstream_non_nomenclature_expression_limits"])
            a_map_delta = str(row.get("a_delta", ""))
            no_direct_borrow = "只按已裁的有限中文背景／语义比较使用；不据此断定作者直接借用、最早出处、小说机制或未由本C实读的版本。"
            claim_text = (
                f"本C对{item_id}的有限适用：{local_use}\n"
                f"该来源只提供其实际资格行所载的中文背景（来源键{source_key}）；"
                f"本地声源、条件、阶段和不确定性仍由上述本C行及锚文本承担。{no_direct_borrow}"
            )
            notes = (
                f"来源键：{source_key}；当前P/C/A任务：{docs['ids']['producer']} / {docs['ids']['counter_review']} / {docs['ids']['adjudication']}；"
                f"C行锁：{refs['counter_review']['path']}#{c_scope['start_line']}；A定位差分摘要（非引文）：{a_map_delta}；"
                "正式evidence_receipt_id留空，待最终PROJECT绑定。"
            )
            if is_item:
                if claim_counter > CURRENT_CLAIM_END:
                    raise ValueError("ZHOR-L115 allocation exceeded reserved range")
                claim_id = f"ZHOR-{claim_counter:06d}"
                claim_counter += 1
                claim = {
                    "claim_id": claim_id, "item_id": item_id,
                    "claim_type": str(spec["claim_type"]), "lineage": str(spec["lineage"]),
                    "claim_text": claim_text, "source_id": sid, "locator": str(spec["url"]),
                    "evidence_excerpt_or_fact": fact, "accessed_at": str(spec["accessed_at"]),
                    "evidence_receipt_id": "", "status": "supported", "notes": notes,
                }
                claim_rows.append(claim)
                required_claim_ids.append(claim_id)
                member_claim_ids.append(claim_id)
            else:
                external_claims.append({
                    "claim_type": str(spec["claim_type"]), "lineage": str(spec["lineage"]),
                    "claim_text": claim_text, "source_id": sid, "locator": str(spec["url"]),
                    "evidence_excerpt_or_fact": fact, "accessed_at": str(spec["accessed_at"]),
                    "notes": notes,
                })

        # Include the actual source table rows for excluded/error-only keys as
        # explicit non-adoptions, never as claims or sources.
        rejected_source_lines = []
        for rejected_key in input_rejected[item_id]:
            if ":" not in rejected_key:
                rejected_source_lines.append(f"{rejected_key}：沿A/C撤用或不作本项正向claim。")
                continue
            ns, key = rejected_key.split(":", 1)
            alias = "H" if (ns, key) == ("soul", "E01") else key
            found = key_segment(source_lines[ns], alias, keynames[ns])
            rejected_source_lines.append(
                f"{rejected_key}：明确不登记为正向来源／claim；"
                + (found[0] if found else "该来源键仅由锁定旧链指向，完整限制见锁C/A。")
            )

        legacy_candidates = source_ref_attachments(map_obj, item_id, legacy_evidence_refs)
        attachments = linked_attachments(refs, root_ref_texts, legacy_candidates)
        evidence: OrderedDict[tuple[str, str], dict[str, str]] = OrderedDict()
        for ref in [*refs.values(), *common_ref_values, *legacy_candidates]:
            evidence[(ref["path"], ref["sha256"])] = ref
        for attachment in attachments:
            ref = attachment["artifact"]
            evidence[(ref["path"], ref["sha256"])] = ref

        if is_item:
            interpretation = (
                f"{owner['zh_form']}｜{anchor_ref['anchor']}\n"
                f"当前候选本书义／结构：{owner['notes']}\n"
                f"当前生成中文锚：{anchor_text}\n"
                f"锁C逐项解释：{c_excerpt}"
            )
            name_ids = sorted(
                name_id for name_id, name_row in relevant_names.items()
                if name_row["item_id"] == item_id and name_row["status"] in {"reviewed", "approved"}
            )
            target_ids = [item_id]
            later_guidance = ""
        else:
            interpretation = (
                f"TP材料原文（完整保留）：\n{tp_entry['body']}\n"
                f"当前本书锚 {anchor_ref['anchor']}：{anchor_text}\n"
                f"锁C逐项解释：{c_excerpt}"
            )
            name_ids = []
            target_ids = []
            later_guidance = str(row.get("tp_downstream_non_nomenclature_expression_limits") or "")

        a_summary = str(row.get("a_delta", ""))
        source_limit_lines = []
        for spec in selected_specs:
            source_limit_lines.append(f"{spec['key']} 实际采用来源行：{spec['raw_line']}")
        full_a = texts["adjudication"]
        limits = (
            "A明确差分优先，其次为完整C成员／来源资格／条件，最后仅保P未冲突部分。\n"
            "A映射图逐项差分摘要（不是原A引文）：" + a_summary + "\n"
            "原P命中成员行（仅在不与C/A冲突处继承）：" + p_excerpt + "\n"
            "原C逐项成员行（逐字）：" + c_excerpt + "\n"
            "原C中本项正向采用来源资格行：\n" + ("\n".join(source_limit_lines) if source_limit_lines else "本项无正向外部claim。") + "\n"
            "图列但本项不作正向来源的键：\n" + ("\n".join(rejected_source_lines) if rejected_source_lines else "无。") + "\n"
            "原C source_chain_refs：" + json.dumps(row.get("source_chain_refs", []), ensure_ascii=False) + "\n"
            "原A完整锁稿随本组附入；其中未明确指向本ID的其他成员事实不移作本项事实：\n" + full_a
        )
        if row.get("tp_downstream_non_nomenclature_expression_limits"):
            limits += "\nTP非术语表达限制（逐字承接）：" + str(row["tp_downstream_non_nomenclature_expression_limits"])

        group = {
            "group_id": group_id,
            "input_ids": [input_key],
            "mode": mode,
            "item_ids": target_ids,
            "required_claim_ids": required_claim_ids,
            "rationale": (
                f"输入 {item_id}：按映射A差分摘要、锁C逐项行及P未冲突部分消费。"
                f"\nA差分摘要（非逐字引文）：{a_summary}\nP原成员行：{p_excerpt}\nC原成员行：{c_excerpt}"
            ),
            "in_book_interpretation": interpretation,
            "limits": limits,
            "evidence": list(evidence.values()),
            "local_anchors": [anchor_ref],
            "destination": None,
            "later_translation_guidance": later_guidance,
        }

        if mode == "reuse":
            if is_item and not required_claim_ids:
                raise ValueError(f"positive NOM input lacks a qualified claim: {item_id}")
            if not is_item and not external_claims:
                raise ValueError(f"positive TP-only input lacks eight-string external_claims: {item_id}")
            member = {
                "item_id": item_id if is_item else "",
                "claim_ids": sorted(member_claim_ids),
                "source_ids": sorted({str(spec["source_id"]) for spec in []}),
                "name_analysis_ids": name_ids,
                "local_anchors": [anchor_ref],
                "adjudication_excerpt": a_excerpt,
                "projection_sha256": "",
                "input_ids": [input_key],
                "external_claims": external_claims,
                "reviewed_scope": c_scope,
            }
            if is_item:
                member["source_ids"] = sorted({claim["source_id"] for claim in claim_rows if claim["claim_id"] in member_claim_ids})
            else:
                member["source_ids"] = sorted({claim["source_id"] for claim in external_claims})
            chain = {
                "schema_version": 2,
                "producer": {"task_id": docs["ids"]["producer"], "artifact": refs["producer"]},
                "counter_review": {
                    "task_id": docs["ids"]["counter_review"], "artifact": refs["counter_review"],
                    "locks_producer_sha256": refs["producer"]["sha256"],
                },
                "adjudication": {
                    "task_id": docs["ids"]["adjudication"], "artifact": refs["adjudication"],
                    "locks_counter_review_sha256": refs["counter_review"]["sha256"],
                    "disposition": "adopted-with-limits", "disposition_excerpt": full_a.split("\n\n", 1)[1].split("\n\n", 1)[0].strip(),
                },
                "members": [member],
            }
            if attachments:
                chain["attachments"] = attachments
            group["inherited_chain"] = chain
            tables_for_projection = {
                "chinese-origins": claim_rows,
                "name-analysis": list(relevant_names.values()),
            }
            source_metadata = {row["source_id"]: row for row in source_rows}
            member["projection_sha256"] = pipeline.canonical_payload_sha256(
                pipeline._m2_external_inherited_member_projection(
                    group, member, tables=tables_for_projection, source_metadata=source_metadata,
                )
            )
        else:
            # Withdrawals, correction-only and no-extra rows deliberately carry
            # no false positive inherited chain or source claim.
            group["required_claim_ids"] = []

        groups.append(group)
        summary = batch_group_summary.setdefault(batch, {"groups": 0, "reuse": 0, "no_additional": 0, "items": 0, "tp_only": 0})
        summary["groups"] += 1
        summary["reuse" if mode == "reuse" else "no_additional"] += 1
        summary["items" if is_item else "tp_only"] += 1

    if claim_counter - 1 > CURRENT_CLAIM_END:
        raise ValueError("ZHOR IDs exceed the exclusive L115 allocation")
    if len(source_rows) > 1000:
        raise ValueError("source ID range exceeds the exclusive L115 allocation")

    migration_ref = rel_ref("data/nomenclature/discovery/r1-20261003-tp-current-source-consumption.producer.md")
    if migration_ref["sha256"] != "94AA69768357272F03EB85D28251EBC8E8984444871C0C10AFDDB0AFF7BC26D1":
        raise ValueError("TP migration evidence differs from the current accepted source-consumption lock")
    document = {
        "schema_version": 2,
        "source_critical_sha256": map_obj["locks"]["chinese_critical_text"]["sha256"],
        "input_locks": list(pipeline.M2_EXTERNAL_INPUT_LOCKS),
        "tp_source_migration": {
            "from_critical_sha256": pipeline.M2_EXTERNAL_TP_CRITICAL,
            "to_critical_sha256": map_obj["locks"]["chinese_critical_text"]["sha256"],
            "evidence": [migration_ref],
        },
        "prior_snapshot": {
            "path": "data/editorial/history/m2-chinese-nomenclature-snapshot-E32D51DD6AABAD758811C1184CD7CFA0253AC7C8406CC56917D1B3D4AF4F7504.json",
            "sha256": "E32D51DD6AABAD758811C1184CD7CFA0253AC7C8406CC56917D1B3D4AF4F7504",
        },
        "dispositions": groups,
        "notes": (
            f"当前L115本job组合，由thread.started真实身份 {task_id} 生成。映射图锁 {MAP_SHA}；" 
            "本片段覆盖图内115个唯一输入，来源图成员和仍按57+28+30记录；只作局部验证与待PROJECT消费的draft，不构成整体输入census、正式接收或M2 accepted。"
        ),
    }
    PAYLOAD_DIR.mkdir(parents=True, exist_ok=True)
    write_tsv(PAYLOAD_DIR / "chinese-origins.tsv", pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"], claim_rows)
    write_tsv(PAYLOAD_DIR / "sources.tsv", pipeline.RESEARCH_SOURCE_HEADER, source_rows)
    dump_json(PAYLOAD_DIR / "input-dispositions.fragment.json", document)

    summary = {
        "task_id_from_thread_started": task_id,
        "map_sha256": MAP_SHA,
        "map_member_sum": map_obj["scope"]["member_sum"],
        "map_input_count": len(map_obj["inputs"]),
        "unique_input_ids": len({row["id"] for row in map_obj["inputs"]}),
        "groups": len(groups),
        "positive_groups": sum(x["mode"] == "reuse" for x in groups),
        "no_additional_groups": sum(x["mode"] == "no-additional-external" for x in groups),
        "chinese_origin_claims": len(claim_rows),
        "new_sources": len(source_rows),
        "first_zhor": claim_rows[0]["claim_id"] if claim_rows else None,
        "last_zhōr": claim_rows[-1]["claim_id"] if claim_rows else None,
        "zhōr_range_exclusive": [CURRENT_CLAIM_START, CURRENT_CLAIM_END],
        "source_prefix": CURRENT_SOURCE_PREFIX,
        "batch_groups": batch_group_summary,
        "full_pool_complete": False,
        "formal_assembly_or_acceptance": False,
        "m3_or_translation": False,
    }
    dump_json(HERE / "build-summary.json", summary)
    return summary


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, indent=2))
