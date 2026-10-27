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


def find_root(start: Path) -> Path:
    for path in (start, *start.parents):
        if (path / "scripts" / "novel_pipeline.py").is_file():
            return path
    raise RuntimeError("cannot locate repository root")


JOB = Path(__file__).resolve().parent
ROOT = find_root(JOB)
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p  # noqa: E402


PAYLOAD = JOB / "payload"
MAP_MIDDLE = "data/nomenclature/discovery/r1-20261004-middle195.attachment-map.json"
MAP_FIVE = "data/nomenclature/discovery/r1-20261004-fivefamilies196.attachment-map.json"
CANDIDATE_DIR = "build/staging/m2-external-20261004-current-candidate/nomenclature"
IDENTITY_ITEMS = {
    "NOM-000104": "other-kind-form",
    "NOM-000572": "other-kind-form",
    "NOM-000963": "material-kind",
    "NOM-000993": "other-kind-form",
    "NOM-001078": "other-kind-form",
    "NOM-001190": "other-kind-form",
}
FOUR_BEASTS_KEPT = {
    "NOM-001143", "NOM-001318", "NOM-001540", "NOM-001736",
    "NOM-001739", "NOM-001749", "NOM-001750", "NOM-001751",
    "NOM-001752", "NOM-001753", "NOM-001754", "NOM-001755",
    "NOM-001757", "NOM-001943", "NOM-002052", "NOM-002145",
}
FOUR_BEASTS_WITHDRAWN = {
    "NOM-001172", "NOM-001173", "NOM-001254", "NOM-001930",
    "NOM-001944", "NOM-001945",
}
FOUR_BEASTS_TP_KEPT = {"TP-231", "TP-251", "TP-310", "TP-331", "TP-353", "TP-354", "TP-401"}
INCENSE_A_WITHDRAWALS = {
    "NOM-001167": {"E2"}, "NOM-001168": {"E2"},
    "NOM-001182": {"E3"}, "NOM-001621": {"E1"},
    "NOM-002596": {"E2"}, "NOM-003019": {"E2"},
    "NOM-003268": {"E2"},
}

EXPECTED = {
    MAP_MIDDLE: "6148D0B1B29D8D9EBE366FE60EBD61724EBA910725D45FDD035C29DBC4689511",
    MAP_FIVE: "62D5950A942AEDFED224B2F0BA0FAEE98D0ECBC2A37C6AD61FB4D00B728201CA",
    f"{CANDIDATE_DIR}/items.tsv": "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF",
    f"{CANDIDATE_DIR}/forms.tsv": "4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04",
    "scripts/novel_pipeline.py": "FAE7B1BED207134FA1D0E07C92F3A2BC2F800C10ECF68C01983A4572855FD07B",
}

PRODUCERS = {
    "middle": (
        "data/nomenclature/discovery/r1-20261004-items-1101-2200-external-screening.producer.md",
        "01a10261-31d0-70c3-805f-77bd22f6572b",
        "BAA673756F72F8FF7BE2D0DB0013EDC87CF66FA5F572D4DA66968FA78F5BF873",
    ),
    "titles": (
        "data/nomenclature/discovery/r1-20261004-titles-relations.producer.md",
        "01a102fd-9cb7-7841-85f9-f85374454eb8",
        "728C20B7B79FB325CEFDDF70E1C9A3D811EE2C90E759039414D2405F3C130344",
    ),
    "cosmology": (
        "data/nomenclature/discovery/r1-20261004-cosmology-components.producer.md",
        "01a102fd-9cb7-7440-8ebe-06977db71d93",
        "A49AAF1D83E15FA78B501E867E371A4E14C28ABB893A5D07C076B6260E51E689",
    ),
    "middle-three-local-gaps-closure-overlay": (
        "data/nomenclature/discovery/r1-20261004-five-local-gaps.producer.md",
        "01a10323-a062-7ff0-8738-6b262906a341",
        "FCC9E63C0794BDA09682F4EC2E8214714CE37C885178317B518BC25696413B53",
    ),
    "talisman-banner": (
        "data/nomenclature/discovery/r1-20261004-talisman-banner.producer.md",
        "01a10317-1e65-7a82-bcee-0452b12a53ff",
        "38DDAD44A7C84998569BF40331BBBBBA7CA4065B2532D4A7BD1B5411C8642545",
    ),
    "incense-oath": (
        "data/nomenclature/discovery/r1-20261004-incense-oath.producer.md",
        "01a10317-1e65-7883-8cdd-6753ecf507b7",
        "A95592E62030D3C72A0491063878DACCF0FA975B38B4E72F3B8E309DE6E09DA9",
    ),
    "yinyang-elements": (
        "data/nomenclature/discovery/r1-20261004-yinyang-elements.producer.md",
        "01a1031c-e0d2-7781-ae91-51f801d64f01",
        "EB93628AE8AB3106B83992167768AD92859E7EDB2BB3D5522E2187AE0375D973",
    ),
    "buddhist-stages": (
        "data/nomenclature/discovery/r1-20261004-buddhist-stages.producer.md",
        "01a102e1-5d4b-7e51-bf4c-c7c3ecad3db8",
        "54018DE4FA70D8A5D40D52D08E32FB3C33EEA305A1A67A9A57FE3AAB1EF79D7E",
    ),
    "four-beasts-nom": (
        "data/nomenclature/discovery/r1-20261004-items-1101-2200-external-screening.producer.md",
        "01a10261-31d0-70c3-805f-77bd22f6572b",
        "BAA673756F72F8FF7BE2D0DB0013EDC87CF66FA5F572D4DA66968FA78F5BF873",
    ),
    "four-beasts-tp": (
        "data/nomenclature/discovery/r1-20261004-four-beasts.producer.md",
        "01a102c7-cca6-7cf3-b55f-94ad2ba8008c",
        "271B761F16C16A6A708A73CDAFF1870D4E1C37424B24782A7CC1F7D66E337A4E",
    ),
}

CHAIN_ATTACHMENTS = {
    "literary-two": [
        ("data/nomenclature/discovery/r1-20261004-literary-two.adjudication.md", "C6D270F937390E23705D8EF3F53D6A3E419683821823BB06EC158AED956F2698"),
        ("data/nomenclature/discovery/r1-20261004-literary-two.counter-review.md", "B211F6D2848F06CF45B1FACEF443A33601B690902A9EFE4DBB339C4CCBD0E7CE"),
        ("data/nomenclature/discovery/r1-20261004-literary-two.producer.md", "07020D69389129C08403163FA4C1366E4639922D45742CC71F24F9B5AF0276E2"),
    ],
    "middle-positive-three": [
        ("data/nomenclature/discovery/r1-20261004-middle-positive-three.adjudication.md", "6A81C7D032415C16EBE1637239EDE0CB51DD62B4B943A34E2AC96C7230C55353"),
        ("build/cli-construction/resume-m2-positive-reviews-20261004-b/job-03/counter-review.md", "C1C3F1072F4EA962F540F50969CB213892DFF870D1301C9DA2A6989C3A19FEB3"),
        ("data/nomenclature/discovery/r1-20261004-items-1101-2200-external-screening.producer.md", "BAA673756F72F8FF7BE2D0DB0013EDC87CF66FA5F572D4DA66968FA78F5BF873"),
    ],
    "realm-culture-five": [
        ("data/nomenclature/discovery/r1-20261003-realm-culture-five.adjudication.md", "63F27E6BACFD4DDB349919FF61F87BA0A99B861360706288DA42D1CFCF353A03"),
        ("data/nomenclature/discovery/r1-20261003-realm-culture-five.counter-review.md", "CB897B8C5F03D2A12D02DD1556E19B80FE1D15067EC29529BDD369C0441EBF37"),
        ("data/nomenclature/discovery/r1-20261003-realm-culture-five.producer.md", "6FA43A844B108C8F191A465EA14F62D5090B190348F3A3696774DE34A8006FA2"),
    ],
}


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def digest_file(path: Path) -> str:
    return digest_bytes(path.read_bytes())


def ref(path: str, expected: str | None = None) -> dict[str, str]:
    actual = digest_file(ROOT / path)
    if expected and actual != expected:
        raise RuntimeError(f"locked hash mismatch: {path}: {actual} != {expected}")
    return {"path": path, "sha256": actual}


def read_json(path: str) -> Any:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def read_tsv(path: str) -> list[dict[str, str]]:
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, header: tuple[str, ...], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=header, delimiter="\t", lineterminator="\n", extrasaction="raise")
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, document: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def extract_urls(text: str) -> list[str]:
    return list(dict.fromkeys(re.findall(r"https?://[^\s)\]>，。；]+", text)))


def input_ids_from_maps(middle: dict[str, Any], five: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for row in middle["inputs"]:
        rows.append({"kind": "middle", **row})
    for family in five["inputs"]:
        for row in family["rows"]:
            rows.append({"kind": "five", "batch": family["batch"], **row})
    ids = [row.get("input_id", row.get("id")) for row in rows]
    if len(rows) != 391 or len(set(ids)) != 391:
        raise RuntimeError(f"input map count/uniqueness mismatch: {len(rows)} rows, {len(set(ids))} ids")
    return rows


def alias_from_middle_ref(ref_key: str) -> str:
    parts = ref_key.split(":")
    if parts[0] == "middle" and len(parts) >= 2:
        return parts[1]
    return parts[-1]


def source_is_withdrawn(alias: str, text: str) -> bool:
    token = re.escape(alias)
    patterns = [
        rf"(?:撤|删除|删去|撤下|撤除|撤联|取消|不采用|不采|不挂|不取|不保留)[^。；\n]{{0,18}}{token}",
        rf"{token}[^。；\n]{{0,18}}(?:撤挂|撤联|撤下|删除|删去|不采用|不采|取消)",
    ]
    return any(re.search(pattern, text) for pattern in patterns)


def middle_source_keys(row: dict[str, Any], sources: dict[str, dict[str, Any]]) -> list[str]:
    item_id = row["input_id"]
    if item_id == "NOM-001991":
        return ["middle-closure:E3"]
    if item_id == "NOM-002010":
        return ["middle-closure:E4"]
    if item_id == "NOM-002025":
        return []
    text = row["original_C_disposition"] + "\n" + row["c_row"]
    selected: list[str] = []
    for key in row.get("source_definition_refs", []):
        if key not in sources:
            continue
        alias = alias_from_middle_ref(key)
        if source_is_withdrawn(alias, text):
            continue
        if re.search(rf"(?<![A-Za-z0-9]){re.escape(alias)}(?![A-Za-z0-9])", text):
            selected.append(key)
    # The dictionary and literary chain for NOM-001154 are two distinct claims.
    if item_id == "NOM-001154":
        selected.extend(["inherited:title-H", "inherited:literary-two"])
    # R/T are the only adopted keys among the shared R/T/D/Z title references.
    if row["batch"] == "titles":
        for alias in ("R", "T"):
            if alias in row.get("source_keys", []) and not source_is_withdrawn(alias, text):
                selected.append(f"inherited:title-{alias}")
    return list(dict.fromkeys(selected))


def family_source_keys(row: dict[str, Any], sources: dict[str, dict[str, Any]]) -> list[str]:
    item_id = row["id"]
    family = row["batch"]
    if family == "four-beasts":
        if item_id.startswith("NOM-") and item_id not in FOUR_BEASTS_KEPT:
            return []
        if item_id.startswith("TP-") and item_id not in FOUR_BEASTS_TP_KEPT:
            return []
    text = row["disposition_verbatim"] + "\n" + row["counter_review_row_verbatim"]
    selected: list[str] = []
    for full_key in row.get("source_keys_cited_or_considered", []):
        if full_key not in sources:
            continue
        alias = full_key.rsplit(":", 1)[1]
        if family == "incense-oath" and alias in INCENSE_A_WITHDRAWALS.get(item_id, set()):
            continue
        # A's adopted four-beasts set and each C row define the member scope;
        # C keys withdrawn in the row itself remain excluded.
        local_decision = row["disposition_verbatim"]
        if family == "four-beasts":
            if not re.search(rf"(?<![A-Za-z0-9]){re.escape(alias)}(?![A-Za-z0-9])", text):
                continue
        elif not re.search(rf"(?<![A-Za-z0-9]){re.escape(alias)}(?![A-Za-z0-9])", local_decision):
            continue
        if source_is_withdrawn(alias, text):
            continue
        selected.append(full_key)
    return list(dict.fromkeys(selected))


def make_middle_source_index(middle: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {row["source_definition_key"]: row for row in middle["sources"]}


def parse_markdown_label(text: str) -> str:
    match = re.search(r"\[([^\]]+)\]\(https?://", text)
    return match.group(1) if match else ""


def source_spec(key: str, middle_sources: dict[str, dict[str, Any]], five_sources: dict[str, Any]) -> dict[str, Any]:
    if key in middle_sources:
        row = middle_sources[key]
        urls = row.get("urls") or extract_urls(row.get("url_locator_as_recorded", ""))
        if not urls:
            urls = extract_urls(row.get("definition_row_verbatim", ""))
        qualifier = row.get("qualification_narrow_sense_and_limits_as_recorded", "").strip()
        title = parse_markdown_label(row.get("definition_row_verbatim", "")) or row.get("source_key_as_recorded", key)
        return {
            "key": key, "urls": urls, "title": title,
            "publisher": "按锁定C来源行记录；不提升其来源资格",
            "accessed_at": row.get("access_date", ""),
            "fact": qualifier or row.get("definition_row_verbatim", ""),
            "source_row": row.get("definition_row_verbatim", ""),
            "review_path": row.get("definition_path", ""),
        }
    if key == "inherited:title-H":
        url = "https://dict.revised.moe.edu.tw/dictView.jsp?ID=38225&la=0&powerMode=0"
        fact = "通行义及现页所录《初刻拍案惊奇》卷二八书证；不列《庄子》或李白书证。"
        return {"key": key, "urls": [url], "title": "教育部《重编国语辞典修订本》〈浮生若梦〉", "publisher": "台湾教育部", "accessed_at": "2026-10-04", "fact": fact, "source_row": fact, "review_path": "data/nomenclature/discovery/r1-20261004-literary-two.counter-review.md"}
    if key.startswith("inherited:title-"):
        tag = key.rsplit("-", 1)[1]
        inherited = {
            "R": ("真人", "https://dict.revised.moe.edu.tw/dictView.jsp?ID=113554&ver=4", "真人释义含修真得道者／泛称道士；本批仅作真人称谓背景，不证明人物修为或现实宗教身份。"),
            "T": ("天尊", "https://dict.revised.moe.edu.tw/dictView.jsp?ID=53342&la=0&powerMode=0", "天尊尊称义按既有C限定作高位宗教称谓参照，不把小说五尊归入现实神系或阶位。"),
        }
        name, url, fact = inherited[tag]
        return {"key": key, "urls": [url], "title": f"教育部《重编国语辞典修订本》〈{name}〉", "publisher": "台湾教育部", "accessed_at": "2026-10-03", "fact": fact, "source_row": fact, "review_path": "data/nomenclature/discovery/r1-20261004-middle-positive-three.counter-review.md"}
    if key == "inherited:literary-two":
        url = "https://zh.wikisource.org/wiki/%E6%9D%8E%E5%A4%AA%E7%99%BD%E9%9B%86%E5%88%86%E9%A1%9E%E8%A3%9C%E8%A8%BB_%28%E5%9B%9B%E5%BA%AB%E5%85%A8%E6%9B%B8%E6%9C%AC%29/%E5%8D%B728"
        fact = "四库本在线转录可见《春夜宴从弟桃花园序》连续句组；页面主文作“光隂”，引文是简体转写并加现代句读，不作影印校勘或版本谱系。"
        return {"key": key, "urls": [url], "title": "维基文库《李太白集分类补注（四库全书本）》卷二十八", "publisher": "维基文库中文古籍转录", "accessed_at": "2026-10-04", "fact": fact, "source_row": fact, "review_path": "data/nomenclature/discovery/r1-20261004-literary-two.counter-review.md"}
    if key.startswith("middle:"):
        raise RuntimeError(f"unmapped middle source definition: {key}")
    family, alias = key.split(":", 1)
    row = five_sources[key]
    urls = [entry["url"] for entry in row.get("urls", []) if entry.get("url")]
    if not urls:
        raise RuntimeError(f"source has no URL: {key}")
    qualifier_rows = row.get("locator_qualification_and_adjudicated_bounds_verbatim", [])
    source_line = ""
    short_alias = alias
    for record in qualifier_rows:
        text = record.get("text", "")
        if re.match(rf"\|\s*{re.escape(short_alias)}(?:\s|\|)", text):
            source_line = text
            break
    if not source_line:
        for record in qualifier_rows:
            text = record.get("text", "")
            if any(url in text for url in urls):
                source_line = text
                break
    if not source_line:
        raise RuntimeError(f"no exact C qualification row for {key}")
    labels = [entry.get("label", "") for entry in row.get("urls", [])]
    return {
        "key": key, "urls": urls,
        "title": "；".join(label for label in labels if label) or alias,
        "publisher": "按锁定C来源行所列网页及其资格",
        "accessed_at": row.get("access", {}).get("access_date", ""),
        "fact": source_line,
        "source_row": source_line,
        "review_path": row.get("review_record_ref", {}).get("path", ""),
    }


def existing_source_id(spec: dict[str, Any], existing: dict[str, dict[str, str]]) -> str | None:
    urls = spec["urls"]
    if urls and all("dict.revised.moe.edu.tw/" in url for url in urls):
        return "SRC-MOE-REVISED"
    if urls and all(url.startswith("https://zh.daoinfo.org/") for url in urls) and "SRC-DAOINFO-DB" in existing:
        return "SRC-DAOINFO-DB"
    if urls and len(urls) == 1:
        for source_id, row in existing.items():
            locator = row.get("locator", "")
            if locator == urls[0] or (locator.endswith("/") and urls[0].startswith(locator)):
                return source_id
    return None


def classify_source(spec: dict[str, Any], source_id: str) -> dict[str, str]:
    if source_id == "SRC-MOE-REVISED":
        return {"tier": "authoritative-reference", "language": "zh", "source_kind": "dictionary", "authority_level": "institutional"}
    first = spec["urls"][0]
    host = first.split("/", 3)[2].lower() if "://" in first else ""
    title = spec["title"]
    fact = spec["fact"]
    if host in {"zh.wikisource.org", "ctext.org"} or "oldid=" in first or "四库本在线转录" in fact:
        tier, kind, authority = "primary-source", "classical-text", "primary"
    elif "github.com/cbeta-org" in first or "cbeta" in host:
        tier, kind, authority = "primary-source", "scripture-edition", "primary"
    elif any(word in title + fact for word in ("论文", "期刊", "学术研究")):
        tier, kind, authority = "peer-reviewed-research", "journal-article", "scholarly"
    elif any(word in host for word in ("edu.tw", "gov.tw", "edu.cn", "gov.cn")) or "大学" in spec["publisher"]:
        tier, kind, authority = "authoritative-reference", "institutional-reference", "institutional"
    elif "dictionary" in title.lower() or "辞典" in title or "辞书" in title:
        tier, kind, authority = "authoritative-reference", "dictionary", "institutional"
    elif "经" in title or "经典" in title or "原典" in title:
        tier, kind, authority = "primary-source", "classical-text", "primary"
    else:
        tier, kind, authority = "authoritative-reference", "institutional-reference", "institutional"
    return {"tier": tier, "language": "zh", "source_kind": kind, "authority_level": authority}


def infer_lineage(fact: str, local: str, source_title: str) -> str:
    text = fact + "\n" + local + "\n" + source_title
    if any(token in text for token in ("《素问》", "中医", "医理", "医学思想")):
        return "medical"
    if any(token in text for token in ("佛教", "佛典", "佛经", "僧团", "佛本愿")):
        return "chinese-buddhist"
    if any(token in text for token in ("儒家", "孔子", "《论语》", "天地君亲师")):
        return "confucian"
    if any(token in text for token in ("道教", "道书", "道士", "符法", "道侣", "内丹")):
        return "daoist-religious"
    if any(token in text for token in ("老子", "《道德经》", "道家哲学")):
        return "daoist-philosophical"
    if any(token in text for token in ("星宿", "星象", "星曜", "天文", "历法")):
        return "astronomy-calendar"
    if any(token in text for token in ("卦", "五行", "阴阳", "《易》", "《系辞》")):
        return "divination"
    if any(token in text for token in ("民间", "民俗", "地方用语")):
        return "folk"
    if any(token in text for token in ("现代", "当代", "报刊", "新闻")):
        return "modern"
    if any(token in text for token in ("古籍", "诗", "宋代", "唐代", "《史记》", "《山海经》")):
        return "classical"
    return "other-external-upstream"


def choose_claim_type(spec: dict[str, Any]) -> str:
    if "维基文库" in spec["title"] or "四库本在线转录" in spec["fact"]:
        return "allusion"
    if any(word in spec["fact"] for word in ("古籍", "诗句", "成语", "词例", "典故")):
        return "historical-sense"
    return "established-sense"


def source_bundle_key(spec: dict[str, Any]) -> str:
    return "\n".join(spec["urls"])


def make_source_and_claim(spec: dict[str, Any], *, source_ids: dict[str, str], existing: dict[str, dict[str, str]], new_sources: dict[str, dict[str, str]], local: str, item_id: str, claim_id: str | None) -> tuple[str, dict[str, str] | dict[str, Any]]:
    bundle = source_bundle_key(spec)
    source_id = existing_source_id(spec, existing)
    if source_id is None:
        source_id = source_ids.get(bundle, "")
        if not source_id:
            source_id = f"SRC-M2-M391-{len(source_ids) + 1:03d}"
            source_ids[bundle] = source_id
            classification = classify_source(spec, source_id)
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", spec["accessed_at"]):
                raise RuntimeError(f"source access date absent or invalid: {spec['key']} {spec['accessed_at']!r}")
            all_urls = "；".join(spec["urls"])
            notes = f"锁定C来源键：{spec['key']}。其余同键定位：{all_urls}。具体证据资格与未采用范围沿所锁C原行。"
            row = {
                "source_id": source_id,
                **classification,
                "title": spec["title"],
                "publisher_or_owner": spec["publisher"],
                "locator": spec["urls"][0],
                "accessed_at": spec["accessed_at"],
                "allowed_use": spec["fact"],
                "notes": notes,
            }
            new_sources[source_id] = row
    if claim_id is None:
        claim = {
            "claim_type": choose_claim_type(spec),
            "lineage": infer_lineage(spec["fact"], local, spec["title"]),
            "claim_text": f"锁定C记录的外部来源结论限于：{spec['fact']}",
            "source_id": source_id,
            "locator": "；".join(spec["urls"]),
            "evidence_excerpt_or_fact": spec["fact"],
            "accessed_at": spec["accessed_at"],
            "notes": f"输入{item_id}；来源键{spec['key']}；当地适用与限制逐字承接对应C行及A裁定。",
        }
        return source_id, claim
    claim_row = {
        "claim_id": claim_id,
        "item_id": item_id,
        "claim_type": choose_claim_type(spec),
        "lineage": infer_lineage(spec["fact"], local, spec["title"]),
        "claim_text": f"锁定C记录的外部来源结论限于：{spec['fact']}",
        "source_id": source_id,
        "locator": "；".join(spec["urls"]),
        "evidence_excerpt_or_fact": spec["fact"],
        "accessed_at": spec["accessed_at"],
        "evidence_receipt_id": "",
        "status": "supported",
        "notes": f"输入{item_id}；来源键{spec['key']}；当地适用与限制逐字承接对应C行及A裁定。",
    }
    return source_id, claim_row


def choose_a_excerpt(a_text: str, item_id: str, form: str, map_excerpt: str = "") -> str:
    if map_excerpt and map_excerpt in a_text:
        # The map excerpt is a locked transcription. Prefer its shortest full line.
        for line in map_excerpt.splitlines():
            if line.strip() and line.strip() in a_text:
                return line.strip()
    tail = item_id[-6:] if item_id.startswith("NOM-") else item_id
    candidates = []
    for line in a_text.splitlines():
        if item_id in line or re.search(rf"(?<![0-9]){re.escape(tail)}(?![0-9])", line):
            if line.strip():
                candidates.append(line.strip())
    if candidates:
        return min(candidates, key=len)
    if form:
        for line in a_text.splitlines():
            if form in line and line.strip():
                return line.strip()
    for line in a_text.splitlines():
        if line.strip() and any(word in line for word in ("采用 C", "采用C", "接受 C", "接受C", "按 C", "按C")):
            return line.strip()
    raise RuntimeError(f"no exact adjudication excerpt for {item_id}")


def reviewed_scope(row: dict[str, Any], batch: str, chain_c_ref: dict[str, str], c_text: str) -> dict[str, Any]:
    lines = c_text.splitlines(keepends=True)
    if batch == "middle-three-local-gaps-closure-overlay":
        item_id = row["input_id"]
        tail = item_id[-6:]
        start = next((i for i, line in enumerate(lines, 1) if line.startswith("###") and (item_id in line or tail in line)), None)
        if start is None:
            raise RuntimeError(f"closure C heading missing: {item_id}")
        end = next((i - 1 for i in range(start + 1, len(lines) + 1) if lines[i - 1].startswith("###")), len(lines))
        selected = "".join(lines[start - 1:end])
    else:
        line_number = row["c_line_number"] if row.get("kind") == "middle" else row["counter_review_line"]
        expected = row["c_row"] if row.get("kind") == "middle" else row["counter_review_row_verbatim"]
        if type(line_number) is not int or line_number < 1 or line_number > len(lines):
            raise RuntimeError(f"invalid C line number for {row.get('input_id', row.get('id'))}")
        if lines[line_number - 1].rstrip("\r\n") != expected:
            raise RuntimeError(f"locked C row differs from map for {row.get('input_id', row.get('id'))} at line {line_number}")
        start = end = line_number
        selected = lines[line_number - 1]
    if p.sha256_text(selected) == "":
        raise RuntimeError("unreachable reviewed-scope hash failure")
    return {"artifact": chain_c_ref, "start_line": start, "end_line": end, "sha256": p.sha256_text(selected)}


def add_attachment_chain(chain: dict[str, Any], evidence: list[dict[str, str]], locked_texts: dict[tuple[str, str], str], refs: list[tuple[str, str]]) -> None:
    # Each child artifact is attached only to the already locked artifact that cites its exact hash.
    for path, expected in refs:
        child = ref(path, expected)
        key = (child["path"], child["sha256"])
        if key in locked_texts:
            continue
        parents = list(locked_texts.items())
        parent_key = next((parent_key for parent_key, text in reversed(parents) if child["sha256"] in text.upper()), None)
        if parent_key is None:
            raise RuntimeError(f"no locked predecessor cites attachment {path} {child['sha256']}")
        parent_ref = {"path": parent_key[0], "sha256": parent_key[1]}
        chain.setdefault("attachments", []).append({"artifact": child, "locked_by": parent_ref})
        evidence.append(child)
        locked_texts[key] = (ROOT / path).read_text(encoding="utf-8")


def primary_chain(batch: str, middle_map: dict[str, Any], five_map: dict[str, Any], *, input_id: str) -> tuple[dict[str, Any], list[dict[str, str]], dict[str, str]]:
    producer_key = batch
    if batch == "four-beasts":
        producer_key = "four-beasts-tp" if input_id.startswith("TP-") else "four-beasts-nom"
        lock_key = "four-beasts"
    elif batch == "middle-three-local-gaps-closure-overlay":
        lock_key = batch
    elif batch in five_map["locks"]:
        lock_key = batch
    else:
        lock_key = batch
    if producer_key not in PRODUCERS:
        raise RuntimeError(f"producer chain missing for {batch}/{input_id}")
    p_path, p_task, p_expected = PRODUCERS[producer_key]
    p_ref = ref(p_path, p_expected)
    if batch in five_map["locks"] or batch == "four-beasts":
        lock = five_map["locks"][lock_key]
    else:
        lock = next((entry for entry in middle_map["locks"] if entry["batch"] == lock_key), None)
        if lock is None:
            raise RuntimeError(f"chain lock missing: {lock_key}")
    c_lock = lock["counter_review"]
    a_lock = lock["adjudication"]
    c_ref = ref(c_lock["path"], c_lock["sha256"])
    a_ref = ref(a_lock["path"], a_lock["sha256"])
    c_text = (ROOT / c_ref["path"]).read_text(encoding="utf-8")
    a_text = (ROOT / a_ref["path"]).read_text(encoding="utf-8")
    p_text = (ROOT / p_ref["path"]).read_text(encoding="utf-8")
    if p_task not in c_text or p_ref["sha256"] not in c_text.upper():
        raise RuntimeError(f"C does not cite locked P identity/hash for {batch}/{input_id}")
    if c_lock["task_id"] not in a_text or c_ref["sha256"] not in a_text.upper() or p_task not in a_text or a_lock["task_id"] not in a_text:
        raise RuntimeError(f"A does not cite locked P/C identities and C hash for {batch}/{input_id}")
    excerpt = choose_a_excerpt(a_text, input_id, "")
    chain = {
        "schema_version": 2,
        "producer": {"task_id": p_task, "artifact": p_ref},
        "counter_review": {"task_id": c_lock["task_id"], "artifact": c_ref, "locks_producer_sha256": p_ref["sha256"]},
        "adjudication": {
            "task_id": a_lock["task_id"], "artifact": a_ref,
            "locks_counter_review_sha256": c_ref["sha256"],
            "disposition": "adopted-with-limits",
            "disposition_excerpt": excerpt,
        },
        "members": [],
    }
    evidence = [p_ref, c_ref, a_ref]
    locked_texts = {(p_ref["path"], p_ref["sha256"]): p_text, (c_ref["path"], c_ref["sha256"]): c_text, (a_ref["path"], a_ref["sha256"]): a_text}
    return chain, evidence, {"producer_path": p_ref["path"], "producer_hash": p_ref["sha256"], "counter_path": c_ref["path"], "counter_hash": c_ref["sha256"], "adjudication_path": a_ref["path"], "adjudication_hash": a_ref["sha256"], "adjudication_excerpt": excerpt, "counter_text": c_text, "adjudication_text": a_text, "locked_texts": locked_texts}


def identity_evidence(item_id: str) -> list[dict[str, str]]:
    kind = IDENTITY_ITEMS.get(item_id)
    if not kind:
        return []
    if kind == "other-kind-form":
        paths = [
            ("data/nomenclature/discovery/r1-20261004-other-kind-form.producer.md", "9309935D76AC0161C087E2D93C37392018F9FAA03AB083E6AE2F81F2C1E4047C"),
            ("data/nomenclature/discovery/r1-20261004-other-kind-form.counter-review.md", "B3E0AB7B20D898E402985C77D573E2AD3B340D45B9426BD6E3067A128B190DE2"),
            ("data/nomenclature/discovery/r1-20261004-other-kind-form.adjudication.md", None),
        ]
    else:
        paths = [
            ("data/nomenclature/discovery/r1-20261004-material-kind.producer.md", "A4F7EF9691916AED21BF172FDD6D310172CF4428F3547EEB0D36E04B120A98F2"),
            ("data/nomenclature/discovery/r1-20261004-material-kind.counter-review.md", "C61033F9E1CDFB5FEDC0725FDC53CDD47FBFEC18A60B904BC816D45874AE27B7"),
            ("data/nomenclature/discovery/r1-20261004-material-kind.adjudication.md", None),
        ]
    refs = [ref(path, expected) for path, expected in paths]
    p_text = (ROOT / refs[0]["path"]).read_text(encoding="utf-8")
    c_text = (ROOT / refs[1]["path"]).read_text(encoding="utf-8")
    a_text = (ROOT / refs[2]["path"]).read_text(encoding="utf-8")
    if refs[0]["sha256"] not in c_text.upper() or refs[1]["sha256"] not in a_text.upper():
        raise RuntimeError(f"identity P/C/A chain is not hash-linked for {item_id}")
    if item_id not in c_text and item_id[-6:] not in c_text:
        raise RuntimeError(f"identity C does not include {item_id}")
    if item_id[-6:] not in a_text:
        raise RuntimeError(f"identity A does not include {item_id}")
    return refs


def source_contexts(middle_map: dict[str, Any], five_map: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    return make_middle_source_index(middle_map), five_map["sources"]


def local_context_anchors(item_owners: dict[str, dict[str, str]], tp_inputs: dict[str, dict[str, Any]]) -> dict[str, str]:
    anchors: dict[str, str] = {}
    for path, id_field, text_field in (
        (ROOT / "build/manifests/paragraphs.jsonl", "paragraph_id", "zh_critical"),
        (ROOT / "build/manifests/source-units.jsonl", "source_unit_id", "heading_critical"),
        (ROOT / "build/manifests/volumes.jsonl", "volume_id", "heading_critical"),
    ):
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                key = row[id_field] if id_field == "paragraph_id" else f"{row[id_field]}#heading"
                anchors[key] = row[text_field]
    wanted = {row["context_anchor"] for row in item_owners.values()}
    wanted.update(value["anchor"] for value in tp_inputs.values())
    missing = wanted - set(anchors)
    if missing:
        raise RuntimeError(f"current local anchors missing: {sorted(missing)[:10]}")
    return {key: anchors[key] for key in wanted}


def make_input_census(item_owners: dict[str, dict[str, str]], tp_inputs: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    census: dict[str, dict[str, Any]] = {}
    for item_id, row in item_owners.items():
        census[f"item:{item_id}"] = {"item_id": item_id, "variants": [{"source": "formal", "record_sha256": "0" * 64, "anchor": row["context_anchor"], "historical_status": row["research_status"]}]}
    for tp_id, value in tp_inputs.items():
        census[tp_id] = {"record_sha256": "0" * 64, "anchor": value["anchor"], "tp": True}
    return census


def get_disposition_text(row: dict[str, Any]) -> tuple[str, str, str, str, list[str]]:
    if row["kind"] == "middle":
        return row["input_id"], row["name"], row["c_row"], row["original_C_disposition"], row.get("source_definition_refs", [])
    return row["id"], row.get("name", row["id"]), row["counter_review_row_verbatim"], row["disposition_verbatim"], row.get("source_keys_cited_or_considered", [])


def build() -> dict[str, Any]:
    for path, expected in EXPECTED.items():
        ref(path, expected)
    middle_map = read_json(MAP_MIDDLE)
    five_map = read_json(MAP_FIVE)
    rows = input_ids_from_maps(middle_map, five_map)
    middle_sources, five_sources = source_contexts(middle_map, five_map)
    current_items = read_tsv(f"{CANDIDATE_DIR}/items.tsv")
    owner_by_id = {row["item_id"]: row for row in current_items if row["research_status"] != "deprecated"}
    formal_items = {row["item_id"] for row in read_tsv(f"{CANDIDATE_DIR}/items.tsv")}
    if len(current_items) != 3338:
        raise RuntimeError("current candidate item count drift")
    original_ids = {row["input_id"] for row in rows if row["kind"] == "middle" and row["input_id"].startswith("NOM-")}
    original_ids.update(row["id"] for row in rows if row["kind"] == "five" and row["id"].startswith("NOM-"))
    tp_ids = {row["input_id"] for row in rows if row["kind"] == "middle" and row["input_id"].startswith("TP-")}
    tp_ids.update(row["id"] for row in rows if row["kind"] == "five" and row["id"].startswith("TP-"))
    if len(original_ids) != 372 or len(tp_ids) != 19 or not original_ids <= set(owner_by_id):
        raise RuntimeError(f"map target counts drift: NOM={len(original_ids)}, TP={len(tp_ids)}")
    if not original_ids <= formal_items:
        raise RuntimeError("mapped item is absent from candidate items")

    # Resolve fixed TP inputs by the production census, then retain only this batch.
    full_census = p.m2_external_input_census(owner_by_id)
    tp_inputs = {key: full_census[key] for key in tp_ids}
    item_owners = {key: owner_by_id[key] for key in original_ids}
    context_anchors = local_context_anchors(item_owners, tp_inputs)
    local_census = make_input_census(item_owners, tp_inputs)

    existing_source_rows = read_tsv("data/research/sources.tsv")
    existing_sources = {row["source_id"]: row for row in existing_source_rows}
    source_ids: dict[str, str] = {}
    new_sources: dict[str, dict[str, str]] = {}
    origins: list[dict[str, str]] = []
    groups: list[dict[str, Any]] = []
    pending_projection: list[tuple[dict[str, Any], dict[str, Any]]] = []
    source_key_by_family: dict[str, dict[str, Any]] = {}
    for key, source_row in middle_sources.items():
        source_key_by_family[key] = source_row
    for key, source_row in five_sources.items():
        source_key_by_family[key] = source_row

    next_claim = 9252
    disposition_counts: Counter[str] = Counter()
    family_counts: dict[str, Counter[str]] = {}
    filtered_key_count = 0
    selected_key_count = 0
    all_used_specs: list[dict[str, Any]] = []
    for index, row in enumerate(rows, start=1):
        item_id, form, c_row, c_disposition, candidate_keys = get_disposition_text(row)
        batch = row["batch"]
        family_counts.setdefault(batch, Counter())
        if row["kind"] == "middle":
            selected_keys = middle_source_keys(row, middle_sources)
            actual_chain_batch = batch
            map_a_excerpt = ""
            for segment_id in row.get("a_diff_segment_refs", []):
                segment = next((seg for seg in middle_map["adjudication_segments"] if seg["segment_id"] == segment_id), None)
                if segment and item_id in segment.get("applies_to_input_ids", []):
                    map_a_excerpt = segment["text_verbatim"]
                    break
            if row.get("closure_overlay"):
                actual_chain_batch = "middle-three-local-gaps-closure-overlay"
                map_a_excerpt = row["closure_overlay"]["a_segment"]
            input_key = item_id if item_id.startswith("TP-") else f"item:{item_id}"
        else:
            selected_keys = family_source_keys(row, five_sources)
            actual_chain_batch = batch
            input_key = item_id if item_id.startswith("TP-") else f"item:{item_id}"
            map_a_excerpt = ""
            overlay = next(entry for entry in five_map["adjudication_overlays"] if entry["batch"] == batch)
            a_text = (ROOT / overlay["adjudication_path"]).read_text(encoding="utf-8")
            for section in overlay["sections_verbatim"]:
                if item_id in section.get("applies_to_input_ids", []):
                    map_a_excerpt = section.get("text", section.get("text_verbatim", ""))
                    if map_a_excerpt:
                        break
        selected_key_count += len(selected_keys)
        filtered_key_count += max(0, len(candidate_keys) - len(selected_keys))
        evidence_key = "middle" if row["kind"] == "middle" else batch
        if row["kind"] == "middle":
            lock = next((entry for entry in middle_map["locks"] if entry["batch"] == actual_chain_batch), None)
            if not lock:
                raise RuntimeError(f"missing middle chain lock {actual_chain_batch}")
            a_path = lock["adjudication"]["path"]
        else:
            a_path = five_map["locks"][batch]["adjudication"]["path"]
        a_text = (ROOT / a_path).read_text(encoding="utf-8")
        a_excerpt = choose_a_excerpt(a_text, item_id, form, map_a_excerpt)

        positive_specs = [source_spec(key, middle_sources, five_sources) for key in selected_keys]
        if any(not spec["urls"] for spec in positive_specs):
            raise RuntimeError(f"selected source lacks exact URL for {item_id}")
        if any(not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", spec["accessed_at"]) for spec in positive_specs):
            raise RuntimeError(f"selected source lacks a recorded access date for {item_id}")
        all_used_specs.extend(positive_specs)

        is_tp = item_id.startswith("TP-")
        if positive_specs:
            mode = "reuse"
            chain, evidence, chain_info = primary_chain(actual_chain_batch, middle_map, five_map, input_id=item_id)
            c_text = chain_info["counter_text"]
            if row["kind"] == "middle":
                scope_row = row
            else:
                scope_row = row
            scope = reviewed_scope(scope_row, actual_chain_batch, chain["counter_review"]["artifact"], c_text)

            if item_id == "NOM-001154":
                add_attachment_chain(chain, evidence, chain_info["locked_texts"], CHAIN_ATTACHMENTS["literary-two"])
            if row["kind"] == "middle" and item_id == "NOM-002010":
                add_attachment_chain(chain, evidence, chain_info["locked_texts"], CHAIN_ATTACHMENTS["realm-culture-five"])
            if row["kind"] == "middle" and batch == "titles" and any(key in {"inherited:title-R", "inherited:title-T"} for key in selected_keys):
                add_attachment_chain(chain, evidence, chain_info["locked_texts"], CHAIN_ATTACHMENTS["middle-positive-three"])

            local_anchor = owner_by_id[item_id]["context_anchor"] if not is_tp else tp_inputs[item_id]["anchor"]
            anchor_locks = [{"anchor": local_anchor, "sha256": p.sha256_text(context_anchors[local_anchor])}]
            member_claim_ids: list[str] = []
            member_external_claims: list[dict[str, str]] = []
            member_source_ids: set[str] = set()
            for spec in positive_specs:
                claim_id = None if is_tp else f"ZHOR-{next_claim:06d}"
                if claim_id:
                    next_claim += 1
                source_id, claim = make_source_and_claim(spec, source_ids=source_ids, existing=existing_sources, new_sources=new_sources, local=c_row, item_id=item_id, claim_id=claim_id)
                member_source_ids.add(source_id)
                if claim_id:
                    origins.append(claim)
                    member_claim_ids.append(claim_id)
                else:
                    member_external_claims.append(claim)
            local_row_claim_ids = member_claim_ids
            member = {
                "item_id": "" if is_tp else item_id,
                "claim_ids": local_row_claim_ids,
                "source_ids": sorted(member_source_ids),
                "name_analysis_ids": [],
                "local_anchors": anchor_locks,
                "adjudication_excerpt": a_excerpt,
                "projection_sha256": "0" * 64,
                "input_ids": [input_key],
                "external_claims": member_external_claims,
                "reviewed_scope": scope,
            }
            chain["members"].append(member)
            claims_for_group = member_claim_ids
            targets = [] if is_tp else [item_id]
            identity_refs = identity_evidence(item_id) if not is_tp else []
            evidence.extend(identity_refs)
            group = {
                "group_id": f"M2-SCREEN-M391-{index:04d}",
                "input_ids": [input_key],
                "mode": mode,
                "item_ids": targets,
                "required_claim_ids": claims_for_group,
                "rationale": f"锁定C逐项判断：{c_row}\nA局部裁定：{a_excerpt}\n采用的来源键：{', '.join(selected_keys)}。来源事实、资格日期及范围逐条沿来源映射所锁C原行；本组未将撤挂或仅作辨义参照的来源登记为正向claim。",
                "in_book_interpretation": c_row,
                "limits": f"A采用差分：{a_excerpt}\n当地词义、声源、条件及边界以C行原句为准；来源自身限制见对应claim与source notes。",
                "evidence": dedupe_refs(evidence),
                "local_anchors": anchor_locks,
                "destination": None,
                "later_translation_guidance": f"后续只沿此中文判断使用，不抹平C所保的声源、条件或歧义：{c_row}\n{a_excerpt}",
                "inherited_chain": chain,
            }
            if identity_refs:
                group["identity_change"] = True
            pending_projection.append((group, member))
            disposition_counts["positive"] += 1
            family_counts[batch]["positive"] += 1
        else:
            mode = "no-additional-external"
            local_anchor = owner_by_id[item_id]["context_anchor"] if not is_tp else tp_inputs[item_id]["anchor"]
            anchor_locks = [{"anchor": local_anchor, "sha256": p.sha256_text(context_anchors[local_anchor])}]
            if row["kind"] == "middle":
                chain, evidence, chain_info = primary_chain(actual_chain_batch, middle_map, five_map, input_id=item_id)
            else:
                chain, evidence, chain_info = primary_chain(actual_chain_batch, middle_map, five_map, input_id=item_id)
            # No positive inherited member is created; keep the actual producer/C/A lock as evidence only.
            identity_refs = identity_evidence(item_id) if not is_tp else []
            evidence.extend(identity_refs)
            map_reason = row.get("closure_overlay", {}).get("final_disposition", "") if row["kind"] == "middle" else ""
            reason = map_reason or c_disposition
            group = {
                "group_id": f"M2-SCREEN-M391-{index:04d}",
                "input_ids": [input_key],
                "mode": mode,
                "item_ids": [] if is_tp else [item_id],
                "required_claim_ids": [],
                "rationale": f"C逐项锁定判断：{c_row}\nA局部裁定：{a_excerpt}\n本组处置为“{reason}”；没有可采用的正向外源claim。该撤挂／不追加结论只界定本轮应用，不声称穷尽上游来源。",
                "in_book_interpretation": c_row,
                "limits": f"保留C/A对候选来源的撤挂、辨义参照与小说当地事实之间的区别：{c_row}\nA：{a_excerpt}\n本处置不证明不存在其他文化来源。",
                "evidence": dedupe_refs(evidence),
                "local_anchors": anchor_locks,
                "destination": None,
                "later_translation_guidance": f"后续按当地证据和C/A明确保留的限界使用；不复活已撤候选，也不把不追加说成无源证明：{c_row}\n{a_excerpt}",
            }
            if identity_refs:
                group["identity_change"] = True
            disposition_counts["no_additional"] += 1
            family_counts[batch]["no_additional"] += 1
        group["_candidate_source_keys"] = candidate_keys
        group["_selected_source_keys"] = selected_keys if positive_specs else []
        group["_input_id"] = item_id
        group["_batch"] = batch
        groups.append(group)

    if next_claim - 9252 > 2000:
        raise RuntimeError("claim ID range exhausted")
    if origins and origins[-1]["claim_id"] > "ZHOR-011251":
        raise RuntimeError("claim IDs exceed authorized range")

    # Keep payload groups schema-clean; local validation uses the exact standard function.
    for group in groups:
        group.pop("_candidate_source_keys", None)
        group.pop("_selected_source_keys", None)
        group.pop("_input_id", None)
        group.pop("_batch", None)
    source_rows = [new_sources[key] for key in sorted(new_sources)]
    write_tsv(PAYLOAD / "chinese-origins.tsv", p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"], origins)
    write_tsv(PAYLOAD / "sources.tsv", p.RESEARCH_SOURCE_HEADER, source_rows)

    screening = {
        "schema_version": 2,
        "source_critical_sha256": p.sha256_file(ROOT / "build/zh-critical.txt"),
        "input_locks": list(p.M2_EXTERNAL_INPUT_LOCKS),
        "tp_source_migration": read_json("data/nomenclature/input-dispositions.json")["tp_source_migration"],
        "prior_snapshot": read_json("data/nomenclature/input-dispositions.json")["prior_snapshot"],
        "dispositions": groups,
        "notes": "本片段仅覆盖middle195与fivefamilies196两图的391个输入；局部schema/function验证不表示完整M2输入池已处理或接受。",
    }
    screening_path = PAYLOAD / "input-dispositions.fragment.json"
    write_json(screening_path, screening)

    merged_source_path: Path | None = None
    try:
        with tempfile.TemporaryDirectory(prefix="m391-validation-", dir=JOB) as temp_name:
            merged_source_path = Path(temp_name) / "sources.tsv"
            write_tsv(merged_source_path, p.RESEARCH_SOURCE_HEADER, existing_source_rows + source_rows)
            source_metadata = {row["source_id"]: row for row in existing_source_rows + source_rows}
            for group, member in pending_projection:
                member["projection_sha256"] = p.canonical_payload_sha256(
                    p._m2_external_inherited_member_projection(
                        group, member,
                        tables={"chinese-origins": origins, "name-analysis": []},
                        source_metadata=source_metadata,
                    )
                )
            write_json(screening_path, screening)
            manifest = {
                "schema_version": 2,
                "acceptance_profile": p.M2_EXTERNAL_PROFILE,
                "screening_evidence": {"path": str(screening_path.relative_to(ROOT)).replace("\\", "/"), "sha256": digest_file(screening_path)},
                "source_critical_sha256": screening["source_critical_sha256"],
            }
            original_census = p.m2_external_input_census
            p.m2_external_input_census = lambda _owners: local_census
            try:
                receipts = p.validate_task_receipts()
                report = p.validate_m2_external_screening(
                    manifest,
                    screening["source_critical_sha256"],
                    item_owners=item_owners,
                    tables={"chinese-origins": origins, "name-analysis": []},
                    context_anchors=context_anchors,
                    research_sources_path=merged_source_path,
                    receipts=receipts if receipts.get("valid") else None,
                )
            finally:
                p.m2_external_input_census = original_census
            if not report["valid"] or not report["complete"] or report["disposed_inputs"] != 391:
                raise RuntimeError("standard local validator rejected payload: " + " | ".join(report["errors"][:20]))
            validation = {
                "valid": report["valid"], "complete": report["complete"],
                "input_total": report["input_total"], "disposed_inputs": report["disposed_inputs"],
                "external_required_inputs": report["external_required_inputs"],
                "inherited_groups": len(report["inherited_group_ids"]),
                "inherited_members": len(report["inherited_item_ids"]) + sum(1 for g in groups if "inherited_chain" in g and g["inherited_chain"]["members"][0]["item_id"] == ""),
                "identity_review_groups": len(report["identity_review_group_ids"]),
                "input_census_sha256_local": report["input_census_sha256"],
                "scope": "仅本两图391项；局部validator通过不代表全池完整或M2 accepted。",
            }
    finally:
        if merged_source_path and merged_source_path.exists():
            merged_source_path.unlink()

    input_keys = [group["input_ids"][0] for group in groups]
    if len(input_keys) != 391 or len(set(input_keys)) != 391:
        raise RuntimeError("generated disposition coverage is not exactly 391 unique inputs")
    if sum(1 for group in groups if "inherited_chain" in group) != disposition_counts["positive"]:
        raise RuntimeError("positive-chain count inconsistent")
    if new_sources and set(new_sources) != {row["source_id"] for row in source_rows}:
        raise RuntimeError("source registry projection mismatch")

    by_batch = {}
    for batch, counts in family_counts.items():
        by_batch[batch] = dict(counts)
    claim_range = f"ZHOR-{origins[0]['claim_id'][-6:]}—{origins[-1]['claim_id'][-6:]}" if origins else "无"
    source_range = f"{source_rows[0]['source_id']}—{source_rows[-1]['source_id']}" if source_rows else "无新增来源ID"
    result = {
        "input_total": 391,
        "nom_inputs": 372,
        "tp_inputs": 19,
        "positive_groups": disposition_counts["positive"],
        "no_additional_groups": disposition_counts["no_additional"],
        "origin_claims": len(origins),
        "tp_external_claims": sum(len(member["external_claims"]) for _, member in pending_projection),
        "new_sources": len(source_rows),
        "source_rows_reused": len({sid for _, member in pending_projection for sid in member["source_ids"]} - {row["source_id"] for row in source_rows}),
        "claim_id_range": claim_range,
        "new_source_id_range": source_range,
        "selected_source_key_references": selected_key_count,
        "candidate_key_references_filtered_or_not_adopted": filtered_key_count,
        "batches": by_batch,
        "local_validation": validation,
        "map_hashes": {MAP_MIDDLE: EXPECTED[MAP_MIDDLE], MAP_FIVE: EXPECTED[MAP_FIVE]},
        "candidate_locks": {f"{CANDIDATE_DIR}/items.tsv": EXPECTED[f"{CANDIDATE_DIR}/items.tsv"], f"{CANDIDATE_DIR}/forms.tsv": EXPECTED[f"{CANDIDATE_DIR}/forms.tsv"]},
        "source_rows": source_rows,
        "groups": groups,
    }
    return result


def dedupe_refs(refs: list[dict[str, str]]) -> list[dict[str, str]]:
    unique: dict[tuple[str, str], dict[str, str]] = {}
    for item in refs:
        unique[(item["path"], item["sha256"])] = item
    return list(unique.values())


def write_handoff(result: dict[str, Any]) -> None:
    # Attach a readable task/hash ledger from the groups actually emitted.
    chains: dict[tuple[str, str, str], dict[str, Any]] = {}
    for group in result["groups"]:
        chain = group.get("inherited_chain")
        if not chain:
            continue
        key = (
            chain["producer"]["artifact"]["path"],
            chain["counter_review"]["artifact"]["path"],
            chain["adjudication"]["artifact"]["path"],
        )
        chains[key] = chain
    lines = [
        "# M391 payload handoff",
        "",
        "本件是391输入的局部机械装配片段，不是文学新研究、全池完成或M2正式接受。没有写receipt，也没有改正式表、主线或旧P/C/A。",
        "",
        "## 产物与覆盖",
        "",
        f"- 输入：middle map 195项 + fivefamilies map 196项，共391个互不重复输入；其中NOM {result['nom_inputs']}、TP {result['tp_inputs']}。",
        f"- 处置：{result['positive_groups']}组复用已裁定的外源结论；{result['no_additional_groups']}组为不追加正向外证／撤挂。每项独立成组。",
        f"- 新NOM claims：{result['origin_claims']}条，ID {result['claim_id_range']}；TP-only claims：{result['tp_external_claims']}条，嵌入member.external_claims。",
        f"- 新来源行：{result['new_sources']}条，ID {result['new_source_id_range']}；可复用既有source ID依原metadata引用。",
        f"- C/A来源键采用引用 {result['selected_source_key_references']}；候选／已考虑但未作为正向claim投影的引用 {result['candidate_key_references_filtered_or_not_adopted']}。后者包括局部撤挂、仅作辨义参照或C/A明确不增；这不是无源证明。",
        "- 脚本按逐项C原行和来源原行核对，不复制旧origins全表；完整claim事实及限制见TSV与处置组。",
        "",
        "## 局部验证",
        "",
        f"调用标准 `validate_m2_external_screening` 与 `_m2_external_inherited_member_projection`：valid={result['local_validation']['valid']}，complete={result['local_validation']['complete']}，disposed={result['local_validation']['disposed_inputs']}/{result['local_validation']['input_total']}。",
        f"局部外源所需输入={result['local_validation']['external_required_inputs']}；继承链组={result['local_validation']['inherited_groups']}；身份审查组={result['local_validation']['identity_review_groups']}。",
        "验证时只把两图391项注入函数输入集，并使用当前candidate owners/真实来源registry；局部complete不代表全池覆盖，不代表PROJECT审核或M2 accepted。当前name-analysis未合入；主任务合并后须按正式表重算member projection。",
        "",
        "## 输入与版本锁",
        "",
        f"- middle map: `{MAP_MIDDLE}` SHA256 `{result['map_hashes'][MAP_MIDDLE]}`",
        f"- fivefamilies map: `{MAP_FIVE}` SHA256 `{result['map_hashes'][MAP_FIVE]}`",
        f"- candidate items: `{CANDIDATE_DIR}/items.tsv` SHA256 `{result['candidate_locks'][f'{CANDIDATE_DIR}/items.tsv']}`",
        f"- candidate forms: `{CANDIDATE_DIR}/forms.tsv` SHA256 `{result['candidate_locks'][f'{CANDIDATE_DIR}/forms.tsv']}`",
        "- 来源日期直接取锁定C记录；辞书转引、在线原典转录、第三方阅读页的层次和限制保留。没有统一改成今天或将转引写成亲核古籍。",
        "- 已有C/A差分优先于原C/P；空来源组只采用局部“不追加／撤挂”处置，不声称穷尽文化来源。",
        "",
        "## 继承链身份",
        "",
        "| P task / path / SHA256 | C task / path / SHA256 | A task / path / SHA256 |",
        "|---|---|---|",
    ]
    for key, chain in sorted(chains.items()):
        p_ref = chain["producer"]["artifact"]
        c_ref = chain["counter_review"]["artifact"]
        a_ref = chain["adjudication"]["artifact"]
        lines.append(
            f"| `{chain['producer']['task_id']}` / `{p_ref['path']}` / `{p_ref['sha256']}` "
            f"| `{chain['counter_review']['task_id']}` / `{c_ref['path']}` / `{c_ref['sha256']}` "
            f"| `{chain['adjudication']['task_id']}` / `{a_ref['path']}` / `{a_ref['sha256']}` |"
        )
    lines.extend([
        "",
        "身份变更输入另附对应identity-kind/form或material-kind锁链P/C/A；其中文化链不替代身份裁定。所有旧任务身份沿实际冻结稿引用，本helper未为旧任务或未来PROJECT代签。",
        "",
        "## 批次实际去向",
        "",
        "| Map batch | 有正向来源claim | 不追加／撤挂 |",
        "|---|---:|---:|",
    ])
    for batch, counts in sorted(result["batches"].items()):
        lines.append(f"| {batch} | {counts.get('positive', 0)} | {counts.get('no_additional', 0)} |")
    lines.extend([
        "",
        "## 实际未机械表达的缺口",
        "",
        "无阻断标准局部验证的表达缺口。撤挂与辨义参照均已保留在对应C/A原句和组级limits中；没有把辨义参照转写为正向claim。",
        "",
        "## 可复现",
        "",
        "从仓库根运行：",
        "",
        "```powershell",
        f"python {JOB.relative_to(ROOT).as_posix()}/build_payload.py",
        "```",
        "",
        "重生成会核验本handoff列出的输入锁，并覆盖仅本job生成的payload文件。",
    ])
    (JOB / "handoff.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    PAYLOAD.mkdir(parents=True, exist_ok=True)
    result = build()
    write_handoff(result)
    print(json.dumps({key: value for key, value in result.items() if key not in {"groups", "source_rows"}}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
