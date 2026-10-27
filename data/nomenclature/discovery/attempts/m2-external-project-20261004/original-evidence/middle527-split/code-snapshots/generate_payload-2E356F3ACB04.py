"""Build and locally validate the M329 partial M2 payload from locked inputs.

The script projects already locked P/C/A decisions. It performs no web access,
does not promote the batch to PROJECT/M2 acceptance, and writes only in this job.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
PAYLOAD = JOB / "payload"
PROJECTION = ROOT / "data/nomenclature/discovery/r1-20261004-middle-two.mechanical-projection.json"
ITEMS = ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature/items.tsv"
FORMS = ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature/forms.tsv"
BASE_SOURCES = ROOT / "build/staging/m2-external-20261004-current-candidate/research/sources.tsv"
CRITICAL = ROOT / "build/zh-critical.txt"
PARAGRAPHS = ROOT / "build/manifests/paragraphs.jsonl"
SOURCE_UNITS = ROOT / "build/manifests/source-units.jsonl"
PIPELINE = ROOT / "scripts/novel_pipeline.py"
SCHEMA = ROOT / "data/nomenclature/schema.md"

EXPECTED = {
    PROJECTION: "D1D41E1325F5F18389BE1267F7AEF5EB5A14F55CE8094C61408EB4C89D892255",
    ITEMS: "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF",
    FORMS: "4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04",
    BASE_SOURCES: "E546C05DE99EA08F48C4BF4BAA974474D565754E0E9A4E2A577AF5DCAB41CE66",
    CRITICAL: "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
    PARAGRAPHS: "86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB",
    PIPELINE: "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294",
    SCHEMA: "66285F31A15D89EF29B58ECF9555B90022CA97DE3DBAC02CA6B8E09A2AE06E1A",
}

P_TASK = "01a10261-31d0-70c3-805f-77bd22f6572b"
MAIN_TASK = "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"
P_REF = {
    "path": "data/nomenclature/discovery/r1-20261004-items-1101-2200-external-screening.producer.md",
    "sha256": "BAA673756F72F8FF7BE2D0DB0013EDC87CF66FA5F572D4DA66968FA78F5BF873",
}
CHAINS = {
    "positive-three": {
        "counter_task": "01a102e1-3569-7ee2-8143-47ad2375caef",
        "counter": {
            "path": "data/nomenclature/discovery/r1-20261004-middle-positive-three.counter-review.md",
            "sha256": "C1C3F1072F4EA962F540F50969CB213892DFF870D1301C9DA2A6989C3A19FEB3",
        },
        "adjudication": {
            "path": "data/nomenclature/discovery/r1-20261004-middle-positive-three.adjudication.md",
            "sha256": "6A81C7D032415C16EBE1637239EDE0CB51DD62B4B943A34E2AC96C7230C55353",
        },
        "adjudication_lock": "C1C3F1072F4EA962F540F50969CB213892DFF870D1301C9DA2A6989C3A19FEB3",
        "disposition_excerpt": "中段 R03、R06、R09 共 232 项本批正向挂接审理完毕：采用 C 限定后的 127 项，撤去其余 105 项本轮泛挂。",
    },
    "r02-r04": {
        "counter_task": "01a102c7-f455-7971-8e89-73c0b0ffaf72",
        "counter": {
            "path": "data/nomenclature/discovery/r1-20261004-middle-r02-r04.counter-review.md",
            "sha256": "49F8A441E637EB7DCEE177DCE8A9F9913F41A565F57DFB85B3BDFAFF46AA5DE7",
        },
        "adjudication": {
            "path": "data/nomenclature/discovery/r1-20261004-middle-r02-r04.adjudication.md",
            "sha256": "422C8676C8FCCB70712CE30D72AD2B0B1EF24F890097F1BEC1D3D56EBF129541",
        },
        "adjudication_lock": "49F8A441E637EB7DCEE177DCE8A9F9913F41A565F57DFB85B3BDFAFF46AA5DE7",
        "disposition_excerpt": "明确裁定：**R02 的 26 项限域采用；R04 保留 12 项受限挂接，撤销其余 59 项本次本源／因果通挂。**",
    },
}

SIX_C = {
    "path": "data/nomenclature/discovery/r1-20261004-six-local-interfaces.counter-review.md",
    "sha256": "ACAB09A4F626776F9E1C185857666A1DCDB33281DDB32353BFB20E794929539C",
}
SIX_A = {
    "path": "data/nomenclature/discovery/r1-20261004-six-local-interfaces.adjudication.md",
    "sha256": "2BBA36894D8D5B8C78FD01AC6C5C4318BDEFBAC42251121EF8B7F8A1763B7150",
}
SIX_C_TASK = "01a1044b-984f-71b1-b4c9-7533eea97925"
SIX_A_EXCERPT = "采用独立C对六项的有界结论，关闭这六个尚未落实的背景适用接口"

OTHER_KIND_CHAIN = {
    "producer_task": "01a103bb-e58e-77e0-a98a-54bdf3f9fc12",
    "counter_task": "01a103e2-e669-7843-bf26-4a3c0eeb9867",
    "producer": {
        "path": "data/nomenclature/discovery/r1-20261004-other-kind-form.producer.md",
        "sha256": "9309935D76AC0161C087E2D93C37392018F9FAA03AB083E6AE2F81F2C1E4047C",
    },
    "counter": {
        "path": "data/nomenclature/discovery/r1-20261004-other-kind-form.counter-review.md",
        "sha256": "B3E0AB7B20D898E402985C77D573E2AD3B340D45B9426BD6E3067A128B190DE2",
    },
    "adjudication": {
        "path": "data/nomenclature/discovery/r1-20261004-other-kind-form.adjudication.md",
        "sha256": "322230770A71B299316AFE9CECF04AADB2AB89378BDF92C3D9FC53732D612FE4",
    },
}
OTHER_KIND_IDS = {"NOM-001150", "NOM-001200", "NOM-001362", "NOM-001363"}
OTHER_KIND_A_EXCERPT = "采用所锁C“50项逐条字段判定”全部50行的类别、词形、锚、中文理由及限制，范围以其责任ID为准。"
OTHER_KIND_A_1362_EXCERPT = "仅保留303→ENT-0101、890→TERM-0484、1362→TERM-0701。候选曾清空不能成为继续清空理由；保留也不转移890指针给2027、不批准1362物种化或重新认可英语。"
OTHER_KIND_C_ROW = "| NOM-001362 | 绿魔蝎魂 | other维持 | 采P保正式；不采候选species | SU-001867-P0006 | 首锚是被镇压者之魂及意志传承；P37亦称受击的魂体。多条显现与使者相连，不足以建立物种，也不能把所有出现硬缩为唯一地底本体。 | TERM-0701：留 |"

SPECIAL_DEPENDENCIES = {
    "NOM-001164": [
        {"path": "data/nomenclature/discovery/r1-20261004-buddhist-stages.counter-review.md", "sha256": "560CFC7907C23927292DB05B0BE933F80DD93BD1757E5A53F7FA4717DAB35971"},
        {"path": "data/nomenclature/discovery/r1-20261004-buddhist-stages.adjudication.md", "sha256": "FCE6BD44CA8302689AD7F14BA879EAEA324FEDAFAC90FC444BF026D7132FF3E8"},
        {"path": "data/nomenclature/discovery/r1-20261004-first-remaining-positive.counter-review.md", "sha256": "4DA5F88F3171F385E47E47C78324013461C32829A5D5FDAE5865800F98749645"},
        {"path": "data/nomenclature/discovery/r1-20261004-first-remaining-positive.adjudication.md", "sha256": "A16DFDB6583B2A620ABAD9F00B3334E86CF1767CEF69506570B12DE6D7E5D16E"},
    ],
    "NOM-001614": [
        {"path": "data/nomenclature/discovery/r1-20261004-artifacts-spells.counter-review.md", "sha256": "9377F6D55D25AC9278270F360A6A2498281CECCA1E655083067ADD29F54D3824"},
        {"path": "data/nomenclature/discovery/r1-20261004-artifacts-spells.adjudication.md", "sha256": "BA157E0E564127581F08CA886210C61592E02C16E9D6AE66C8652BAA67078D16"},
    ],
    "NOM-001734": [
        {"path": "data/nomenclature/discovery/r1-20261004-buddhist-stages.counter-review.md", "sha256": "560CFC7907C23927292DB05B0BE933F80DD93BD1757E5A53F7FA4717DAB35971"},
        {"path": "data/nomenclature/discovery/r1-20261004-buddhist-stages.adjudication.md", "sha256": "FCE6BD44CA8302689AD7F14BA879EAEA324FEDAFAC90FC444BF026D7132FF3E8"},
    ],
    "NOM-001962": [
        {"path": "data/nomenclature/discovery/r1-20261004-yinyang-elements.counter-review.md", "sha256": "221BFE10862913AF6EA4644787815B6478F9485084B051FFB0EAB73EC4468140"},
        {"path": "data/nomenclature/discovery/r1-20261004-yinyang-elements.adjudication.md", "sha256": "D66FCE36893276E1879D33F9055D5FD9539AF61765E6B1FB05D457E3663F5B9D"},
    ],
}

SOURCE_IDS = {
    "WIKISOURCE-HONGFAN-OLDID-10641192": "SRC-M2-M329-001",
    "IFACE-SHISHI-LIU-TIE": "SRC-M2-M329-002",
    "IFACE-CHINESETHOUGHT-YINYANG": "SRC-M2-M329-003",
}
CLAIM_START = 14252
CLAIM_END = 16751
SPECIAL_IDS = {"NOM-001164", "NOM-001614", "NOM-001734", "NOM-001962"}

SPECIAL_CLAIMS: dict[str, dict[str, str]] = {
    "NOM-001164": {
        "source_key": "IFACE-SHISHI-LIU-TIE",
        "claim_type": "historical-sense",
        "lineage": "chinese-buddhist",
        "claim_text": "所继承的已接受中文研究将《释氏六帖》卷三“五衰相现”条限于诸天寿尽、临终衰相背景。它只支持“天人五衰”的寿尽母题比较；不解释指掌古喻，也不把五指、五关与五种临终征兆逐项对应。",
        "locator": "https://tripitaka.cbeta.org/B13n0079_003 | 《释氏六帖》卷三，[0051a13]“五衰相现”条",
        "evidence_excerpt_or_fact": "继承旧有效N1链对《释氏六帖》卷三五衰相现条的限定结论；本轮不声称重新打开CBETA正文。仅用于天人寿尽衰相母题的有限比较。",
        "accessed_at": "2026-08-28",
        "source_id": SOURCE_IDS["IFACE-SHISHI-LIU-TIE"],
        "a_row_prefix": "| NOM-001164 ",
    },
    "NOM-001614": {
        "source_key": "MOE-CALL-WIND-RAIN",
        "claim_type": "established-sense",
        "lineage": "uncertain",
        "claim_text": "《重编国语辞典修订本》〈呼风唤雨〉列神异召风雨语式，另列影响力比喻义；本项只取前者作为呼风、唤雨两门母术名称构件的中文语境，不以词典证明两术同一或小说术界的具体机制。",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=82515；〈呼风唤雨〉",
        "evidence_excerpt_or_fact": "辞典词目列神异召风雨与影响力比喻两义；此项仅采用前者。",
        "accessed_at": "2026-10-04",
        "source_id": "SRC-MOE-REVISED",
        "a_row_prefix": "| NOM-001614 ",
    },
    "NOM-001734": {
        "source_key": "MOE-REINCARNATION",
        "claim_type": "established-sense",
        "lineage": "uncertain",
        "claim_text": "《重编国语辞典修订本》〈輪迴〉兼列通常循环与宗教生命流转义；此处只供王林自述“生死轮回大道”的循环／生命流转辨义，不由词典推定本书术法采用业报或六道机制。",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=67041&q=1&word=%E8%BC%AA%E8%BF%B4；〈輪迴〉",
        "evidence_excerpt_or_fact": "辞典词目兼列通常循环和宗教生命流转义；本项仅据其辨义，不推导小说业报机制。",
        "accessed_at": "2026-10-04",
        "source_id": "SRC-MOE-REVISED",
        "a_row_prefix": "| NOM-001734 ",
    },
    "NOM-001962": {
        "source_key": "IFACE-CHINESETHOUGHT-YINYANG",
        "claim_type": "established-sense",
        "lineage": "uncertain",
        "claim_text": "现代中文术语释文引《系辞上》，说明阴阳成对、相互作用与变化；仅提供中文文化背景，不证明本书阴阳二意的两关、先后、洗涤或晋阶资格是《易》的修炼制度。",
        "locator": "https://www.chinesethought.cn/shuyu_show.aspx?shuyu_id=4683；〈一阴一阳之谓道〉中文页面",
        "evidence_excerpt_or_fact": "中文释文及所引《周易·系辞上》用于说明阴阳成对、相互作用与变化；未直接核验所引古籍版本。",
        "accessed_at": "2026-10-04",
        "source_id": SOURCE_IDS["IFACE-CHINESETHOUGHT-YINYANG"],
        "a_row_prefix": "| NOM-001962 ",
    },
}


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest().upper()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def sha256_text(value: str) -> str:
    return sha256_bytes(value.encode("utf-8"))


def require_hash(path: Path, expected: str) -> None:
    actual = sha256_file(path)
    if actual != expected:
        raise ValueError(f"locked input drift: {path}: {actual} != {expected}")


def root_ref(path: Path) -> dict[str, str]:
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256_file(path)}


def fixed_ref(ref: dict[str, str]) -> dict[str, str]:
    return {"path": ref["path"], "sha256": ref["sha256"].upper()}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames is None:
            raise ValueError(f"TSV lacks a header: {path}")
        return list(reader.fieldnames), list(reader)


def write_tsv(path: Path, header: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=header, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def cell(value: Any) -> str:
    if value is None:
        return ""
    return str(value).replace("\r", " ").replace("\n", " ").replace("\t", " ")


def load_pipeline() -> Any:
    # Avoid writing __pycache__ outside this job while importing the validator.
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT / "scripts"))
    import novel_pipeline  # type: ignore
    return novel_pipeline


def read_locked_docs() -> tuple[dict[str, dict[str, str]], dict[str, str]]:
    refs: dict[str, dict[str, str]] = {"producer": fixed_ref(P_REF), "six-counter": fixed_ref(SIX_C), "six-adjudication": fixed_ref(SIX_A)}
    refs["other-kind-producer"] = fixed_ref(OTHER_KIND_CHAIN["producer"])
    refs["other-kind-counter"] = fixed_ref(OTHER_KIND_CHAIN["counter"])
    refs["other-kind-adjudication"] = fixed_ref(OTHER_KIND_CHAIN["adjudication"])
    for batch, chain in CHAINS.items():
        refs[f"{batch}-counter"] = fixed_ref(chain["counter"])
        refs[f"{batch}-adjudication"] = fixed_ref(chain["adjudication"])
    for item_id, dep_refs in SPECIAL_DEPENDENCIES.items():
        for index, ref in enumerate(dep_refs):
            refs[f"{item_id}-dependency-{index + 1}"] = fixed_ref(ref)
    for label, ref in refs.items():
        require_hash(ROOT / ref["path"], ref["sha256"])

    docs = {
        label: {**ref, "text": (ROOT / ref["path"]).read_text(encoding="utf-8")}
        for label, ref in refs.items()
    }
    p_text = docs["producer"]["text"]
    if sha256_file(ROOT / P_REF["path"]) != P_REF["sha256"]:
        raise ValueError("producer lock changed")
    for batch in CHAINS:
        c = docs[f"{batch}-counter"]["text"]
        a = docs[f"{batch}-adjudication"]["text"]
        chain = CHAINS[batch]
        if P_TASK not in c or P_REF["sha256"] not in c.upper() or P_TASK not in a or chain["counter_task"] not in a or MAIN_TASK not in a:
            raise ValueError(f"original P/C/A identities or locks are not explicit: {batch}")
        if chain["adjudication_lock"] not in a.upper() or chain["disposition_excerpt"] not in a:
            raise ValueError(f"original A lock/disposition excerpt missing: {batch}")
    six_c = docs["six-counter"]["text"]
    six_a = docs["six-adjudication"]["text"]
    if (P_TASK not in six_c or P_REF["sha256"] not in six_c.upper()
            or SIX_C_TASK not in six_a or MAIN_TASK not in six_a
            or SIX_C["sha256"] not in six_a.upper() or SIX_A_EXCERPT not in six_a):
        raise ValueError("six-interface P/C/A chain does not lock the intended artifacts")
    other_p = docs["other-kind-producer"]["text"]
    other_c = docs["other-kind-counter"]["text"]
    other_a = docs["other-kind-adjudication"]["text"]
    if (OTHER_KIND_CHAIN["producer_task"] not in other_c
            or OTHER_KIND_CHAIN["producer"]["sha256"] not in other_c.upper()
            or OTHER_KIND_CHAIN["producer_task"] not in other_a
            or OTHER_KIND_CHAIN["counter_task"] not in other_a
            or MAIN_TASK not in other_a
            or OTHER_KIND_CHAIN["counter"]["sha256"] not in other_a.upper()
            or OTHER_KIND_A_EXCERPT not in other_a
            or OTHER_KIND_C_ROW not in other_c):
        raise ValueError("locked identity C/A does not preserve NOM-001362 as other")
    other_c_rows, _ = member_lines(other_c)
    if (not OTHER_KIND_IDS <= set(other_c_rows)
            or OTHER_KIND_A_1362_EXCERPT not in other_a):
        raise ValueError("locked identity C/A does not cover all already reviewed M329 kind differences")
    for item_id, dep_refs in SPECIAL_DEPENDENCIES.items():
        for dep in dep_refs:
            if dep["sha256"] not in six_c.upper():
                raise ValueError(f"six-interface C does not lock its declared dependency: {item_id}/{dep['path']}")
    return docs, refs


def member_lines(text: str) -> tuple[dict[str, str], dict[str, int]]:
    by_id: dict[str, str] = {}
    line_numbers: dict[str, int] = {}
    for number, line in enumerate(text.splitlines(keepends=True), 1):
        if not line.startswith("| NOM-"):
            continue
        ids = re.findall(r"\bNOM-[0-9]{6}\b", line)
        for item_id in ids:
            if item_id in by_id:
                raise ValueError(f"duplicate member table entry: {item_id}")
            by_id[item_id] = line
            line_numbers[item_id] = number
    return by_id, line_numbers


def exact_line_scope(text: str, line: str, artifact: dict[str, str]) -> dict[str, Any]:
    lines = text.splitlines(keepends=True)
    wanted = line.rstrip("\r\n")
    positions = [index for index, current in enumerate(lines) if current.rstrip("\r\n") == wanted]
    if len(positions) != 1:
        raise ValueError(f"expected one exact reviewed C row; found {len(positions)}")
    index = positions[0]
    return {
        "artifact": fixed_ref(artifact),
        "start_line": index + 1,
        "end_line": index + 1,
        "sha256": sha256_text(lines[index]),
    }


def section_scope(text: str, heading_prefix: str, artifact: dict[str, str]) -> dict[str, Any]:
    lines = text.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.startswith(heading_prefix)]
    if len(starts) != 1:
        raise ValueError(f"expected one locked interface section {heading_prefix!r}, got {len(starts)}")
    first = starts[0]
    last = len(lines)
    for index in range(first + 1, len(lines)):
        if lines[index].startswith("### ") or lines[index].startswith("## "):
            last = index
            break
    selected = "".join(lines[first:last])
    if not selected or not re.search(r"\bNOM-[0-9]{6}\b", selected):
        raise ValueError(f"interface section lacks a member ID: {heading_prefix}")
    return {"artifact": fixed_ref(artifact), "start_line": first + 1, "end_line": last, "sha256": sha256_text(selected)}


def table_member_row(text: str, item_id: str) -> str:
    found = [line for line in text.splitlines() if line.startswith("| NOM-") and re.search(r"(?<![A-Z0-9-])" + re.escape(item_id) + r"(?![A-Z0-9-])", line)]
    if len(found) != 1:
        raise ValueError(f"expected one C member row for {item_id}, found {len(found)}")
    return found[0]


def extract_a_row(text: str, prefix: str) -> str:
    found = [line for line in text.splitlines() if line.startswith(prefix)]
    if len(found) != 1:
        raise ValueError(f"expected one adjudicated A member row {prefix}, found {len(found)}")
    return found[0]


def extract_urls(value: str) -> list[str]:
    return re.findall(r"https?://[^\s，。；|)\]<>]+", value)


def load_anchors() -> dict[str, str]:
    anchors: dict[str, str] = {}
    for path in (PARAGRAPHS, SOURCE_UNITS):
        with path.open("r", encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                if "paragraph_id" in row and "zh_critical" in row:
                    anchors[row["paragraph_id"]] = row["zh_critical"]
                if "source_unit_id" in row and "heading_critical" in row:
                    anchors[f"{row['source_unit_id']}#heading"] = row["heading_critical"]
    return anchors


def build_new_sources(projection: dict[str, Any], existing_sources: list[dict[str, str]], docs: dict[str, dict[str, str]]) -> tuple[list[dict[str, str]], dict[str, str]]:
    evidence = {row["source_key"]: row for row in projection["source_registry_projection"]["source_evidence"]}
    by_id = {row["source_id"]: row for row in existing_sources}
    if len(by_id) != len(existing_sources):
        raise ValueError("duplicate source IDs in the locked current source registry")
    new_rows: list[dict[str, str]] = []

    hongfan = evidence["WIKISOURCE-HONGFAN-OLDID-10641192"]
    suggested = dict(hongfan["suggested_source_registry_row"])
    suggested["source_id"] = SOURCE_IDS["WIKISOURCE-HONGFAN-OLDID-10641192"]
    suggested["notes"] = (
        "固定oldid=10641192；公开电子录文，未核书影或校勘底本。只支持《洪范》该段所见五行列举及文字；"
        "不支持最早出处、全套后世生克机制、小说对象具体规则或作者直接借用。"
        "机械投影原notes保留‘不得分配新SRC号’；本任务按宿主独占的SRC-M2-M329-编号建立局部未接受引用，"
        "不写入正式source registry。"
    )
    new_rows.append(suggested)

    new_rows.extend([
        {
            "source_id": SOURCE_IDS["IFACE-SHISHI-LIU-TIE"],
            "tier": "primary-source",
            "language": "zh",
            "source_kind": "classical-text",
            "authority_level": "primary",
            "title": "《释氏六帖》卷三（CBETA B13n0079_003，汉文电子文本）",
            "publisher_or_owner": "CBETA汉文文本库（数字承载；原编者不在本次声称范围）",
            "locator": "https://tripitaka.cbeta.org/B13n0079_003",
            "accessed_at": "2026-08-28",
            "allowed_use": "承接既有有效中文N1链所核的卷三五衰相现条，用于天人寿尽衰相这一最低背景；不支持小说指掌比喻、五关制度、逐症映射、最早出处或作者直接借用。",
            "notes": "来源资格按具体文本而非站名：这是汉文《释氏六帖》编纂文本，不标作汉译佛经或现代校勘版。原访问日2026-08-28沿既有接受链继承；本次接口C/A未声称重新取得CBETA正文。准确定位B13n0079_003卷三[0051a13]。六接口C/A锁定的最低结论及限度另见handoff所列锁稿。",
        },
        {
            "source_id": SOURCE_IDS["IFACE-CHINESETHOUGHT-YINYANG"],
            "tier": "authoritative-reference",
            "language": "zh",
            "source_kind": "institutional-reference",
            "authority_level": "institutional",
            "title": "中华思想文化术语传播网〈一阴一阳之谓道〉中文页面（4683）",
            "publisher_or_owner": "外语教学与研究出版社（页面署名）",
            "locator": "https://www.chinesethought.cn/shuyu_show.aspx?shuyu_id=4683",
            "accessed_at": "2026-10-04",
            "allowed_use": "只采用中文术语释文关于阴阳成对、相互作用与变化的背景；页面所引《系辞上》不等同本任务直接核验的古籍版本，不将其变成本书两关、序列或晋阶规则。",
            "notes": "动态中文术语页面；C记录页脚署外语教学与研究出版社，页面修订日期未核。仅用中文内容，未用页面英语材料；不声称该页是同行评议论文或古籍校勘本。原访问日2026-10-04。",
        },
    ])

    ids = [row["source_id"] for row in new_rows]
    if len(ids) != len(set(ids)) or set(ids) & set(by_id):
        raise ValueError("new local source IDs collide or repeat")
    if ids != [SOURCE_IDS["WIKISOURCE-HONGFAN-OLDID-10641192"], SOURCE_IDS["IFACE-SHISHI-LIU-TIE"], SOURCE_IDS["IFACE-CHINESETHOUGHT-YINYANG"]]:
        raise ValueError("local source ID ordering changed")

    source_ids = {key: str(row["source_id"]) for key, row in evidence.items() if row.get("source_id")}
    source_ids.update({"WIKISOURCE-HONGFAN-OLDID-10641192": SOURCE_IDS["WIKISOURCE-HONGFAN-OLDID-10641192"]})
    if any(row["source_id"] not in by_id and row["source_id"] not in {x["source_id"] for x in new_rows} for row in new_rows):
        raise ValueError("new source row failed to resolve")

    # Each adopted external reference must be locatable in the actual locked C/A chain.
    corpus_text = "\n".join(doc["text"] for doc in docs.values())
    for source_key, source in evidence.items():
        selected_by_projection = any(source_key in row["adopted_source_keys"] for row in projection["inputs"])
        if not selected_by_projection:
            continue
        urls = extract_urls(source["locator"])
        if not urls or not any(url in corpus_text for url in urls):
            raise ValueError(f"adopted source key is not tied to a successful locked C/A locator: {source_key}")
        source_id = source_ids.get(source_key)
        if source_id and source_id not in by_id and source_id not in {row["source_id"] for row in new_rows}:
            raise ValueError(f"source registry link is missing: {source_key}/{source_id}")
    for row in new_rows:
        if row["locator"] not in corpus_text:
            raise ValueError(f"new source locator is absent from the locked P/C/A evidence: {row['source_id']}")
    return new_rows, source_ids


def build_original_claims(
    projection: dict[str, Any],
    items: dict[str, dict[str, str]],
    c_rows: dict[str, str],
    a_excerpts: dict[str, str],
    source_evidence: dict[str, dict[str, Any]],
    source_ids: dict[str, str],
) -> tuple[list[dict[str, str]], dict[str, list[str]]]:
    proposals = {
        (row["item_id"], row["source_key"]): row
        for row in projection["proposed_chinese_origin_rows"]
        if row["projection_ref"].startswith("external|")
    }
    if len(proposals) != 198:
        raise ValueError(f"expected 198 original external proposals, found {len(proposals)}")
    claims: list[dict[str, str]] = []
    by_item: defaultdict[str, list[str]] = defaultdict(list)
    next_id = CLAIM_START
    for input_row in projection["inputs"]:
        item_id = input_row["input_id"]
        for source_key in input_row["adopted_source_keys"]:
            key = (item_id, source_key)
            proposal = proposals.get(key)
            source = source_evidence.get(source_key)
            source_id = source_ids.get(source_key)
            if proposal is None or source is None or source_id is None:
                raise ValueError(f"adopted source has no exact selected proposal/source row: {item_id}/{source_key}")
            member_limits = proposal.get("member_limits", [])
            if len(member_limits) != 1 or member_limits[0].get("input_id") != item_id:
                raise ValueError(f"member-specific source limit is missing or redirected: {item_id}/{source_key}")
            if not member_limits[0]["limit"]:
                raise ValueError(f"member-specific source limit is blank: {item_id}/{source_key}")
            source_meta = source_ids[source_key]
            fact = cell(proposal["evidence_excerpt_or_fact"])
            if not fact or not cell(source.get("fact", "")):
                raise ValueError(f"adopted source has no bounded source fact: {source_key}")
            row_id = f"ZHOR-{next_id:06d}"
            next_id += 1
            c_row = c_rows[item_id]
            source_notes = (
                f"source_key={source_key}；来源资格={source.get('qualification', '')}；"
                f"版本={source.get('version', '')}；原访问日={source.get('accessed_at', '')}；"
                f"源表状态={source.get('registry_action', '')}"
            )
            notes = [
                "采用当前锁定C/A的限域结论并分配本job新ZHOR编号；不复用projection空claim_id或旧claim状态。",
                f"本项={item_id}；source_key={source_key}；来源限度={member_limits[0]['limit']}",
                "本批原C成员行=" + c_row,
                "本批A明确裁定=" + a_excerpts[item_id],
                "当前items.notes=" + items[item_id].get("notes", ""),
                source_notes,
            ]
            # The C/A application limit belongs to the item/group scope, not
            # necessarily to the source's dictionary fact. Keep both distinct.
            if item_id == "NOM-001240":
                notes.append(
                    "当前A明确保留历史/deprecated身份；该辞典词义claim只用于旧短形的词根背景，"
                    "不复活active、不改owner或正式状态；其短称与NOM-001062的关系及多实例限制按原A整段消费。"
                )
            claim = {
                "claim_id": row_id,
                "item_id": item_id,
                "claim_type": proposal["claim_type"],
                "lineage": proposal["lineage"],
                "claim_text": cell(proposal["claim_text"]),
                "source_id": source_meta,
                "locator": cell(proposal["locator"]),
                "evidence_excerpt_or_fact": fact,
                "accessed_at": proposal["accessed_at"],
                "evidence_receipt_id": "",
                "status": "supported",
                "notes": cell("；".join(notes)),
            }
            claims.append(claim)
            by_item[item_id].append(row_id)
    if next_id - CLAIM_START != 198:
        raise ValueError(f"original claim assignment drifted: {next_id - CLAIM_START}")
    return claims, dict(by_item)


def build_interface_claims(
    items: dict[str, dict[str, str]],
    docs: dict[str, dict[str, str]],
    a_rows: dict[str, str],
    c_sections: dict[str, dict[str, Any]],
    first_id: int,
) -> tuple[list[dict[str, str]], dict[str, str], dict[str, dict[str, Any]]]:
    rows: list[dict[str, str]] = []
    a_excerpts: dict[str, str] = {}
    scope_by_item: dict[str, dict[str, Any]] = {}
    for offset, item_id in enumerate(("NOM-001164", "NOM-001614", "NOM-001734", "NOM-001962")):
        spec = SPECIAL_CLAIMS[item_id]
        row_id = f"ZHOR-{first_id + offset:06d}"
        c_scope = c_sections[item_id]
        a_excerpt = a_rows[item_id]
        c_text = docs["six-counter"]["text"]
        a_text = docs["six-adjudication"]["text"]
        if row_id in {row["claim_id"] for row in rows} or a_excerpt not in a_text:
            raise ValueError(f"six-interface claim/adjudication collision: {item_id}")
        source_id = spec["source_id"]
        if source_id == "SRC-MOE-REVISED":
            source_note = "重用locked current source registry row SRC-MOE-REVISED；具体中文词目URL与原实访日按六接口C/A记录。"
        elif item_id == "NOM-001164":
            source_note = "重用旧有效N1链的受限结论；访问日期沿原登记2026-08-28。本轮六接口C/A未称重新打开CBETA正文。"
        else:
            source_note = "按六接口C/A锁定的中文页面与实访日期建立本job局部SRC引用；不以此创建英语材料或直接古籍版本。"
        claim = {
            "claim_id": row_id,
            "item_id": item_id,
            "claim_type": spec["claim_type"],
            "lineage": spec["lineage"],
            "claim_text": spec["claim_text"],
            "source_id": source_id,
            "locator": spec["locator"],
            "evidence_excerpt_or_fact": spec["evidence_excerpt_or_fact"],
            "accessed_at": spec["accessed_at"],
            "evidence_receipt_id": "",
            "status": "supported",
            "notes": cell(
                f"后出六接口A/C仅覆盖本图实际输入{item_id}；不复用原R04已撤通挂claim ID。"
                f"；六接口C来源键={spec['source_key']}；来源界={source_note}；"
                f"R04原C摘要={table_member_row(docs['r02-r04-counter']['text'], item_id)}；"
                f"R04原A=撤去这两条辞书本源／因果关联，不表示无其他来源。；"
                f"当前items.notes={items[item_id].get('notes', '')}；六接口A行={a_excerpt}"
            ),
        }
        rows.append(claim)
        a_excerpts[item_id] = a_excerpt
        scope_by_item[item_id] = c_scope
    return rows, a_excerpts, scope_by_item


def build_group_evidence(
    item_id: str,
    batch: str,
    docs: dict[str, dict[str, str]],
    refs: dict[str, dict[str, str]],
    extra_refs: list[dict[str, str]],
    common_refs: list[dict[str, str]],
) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
    if item_id in SPECIAL_IDS:
        selected = [refs["producer"], refs["six-counter"], refs["six-adjudication"], *extra_refs]
        for suffix in ("r02-r04-counter", "r02-r04-adjudication"):
            selected.append(refs[suffix])
        attachments = [
            {"artifact": ref, "locked_by": fixed_ref(SIX_C)}
            for ref in [*extra_refs, refs["r02-r04-counter"], refs["r02-r04-adjudication"]]
        ]
    else:
        key = "positive-three" if batch in {"R03", "R06", "R09"} else "r02-r04"
        selected = [refs["producer"], refs[f"{key}-counter"], refs[f"{key}-adjudication"]]
        attachments = []
        if item_id in OTHER_KIND_IDS:
            selected.extend([
                refs["other-kind-producer"],
                refs["other-kind-counter"],
                refs["other-kind-adjudication"],
            ])
    selected.extend(common_refs)
    unique: dict[str, dict[str, str]] = {}
    for ref in selected:
        unique[ref["path"]] = fixed_ref(ref)
    # Every attachment must also appear in the group evidence list.
    return list(unique.values()), attachments


def make_groups(
    projection: dict[str, Any],
    docs: dict[str, dict[str, str]],
    refs: dict[str, dict[str, str]],
    current_items: dict[str, dict[str, str]],
    anchors: dict[str, str],
    c_rows: dict[str, str],
    c_scopes: dict[str, dict[str, Any]],
    a_excerpts: dict[str, str],
    claims_by_item: dict[str, list[str]],
    claims_by_id: dict[str, dict[str, str]],
    common_refs: list[dict[str, str]],
) -> list[dict[str, Any]]:
    source_evidence = {row["source_key"]: row for row in projection["source_registry_projection"]["source_evidence"]}
    result: list[dict[str, Any]] = []
    six_c_text = docs["six-counter"]["text"]
    six_a_text = docs["six-adjudication"]["text"]
    for number, input_row in enumerate(projection["inputs"], 1):
        item_id = input_row["input_id"]
        current = current_items[item_id]
        witness = input_row["identity_witness"]
        for field in ("zh_form", "kind", "context_anchor"):
            if current[field] != witness[field]:
                resolved_earlier = (
                    item_id == "NOM-001362" and field == "kind"
                    and witness[field] == "species" and current[field] == "other"
                )
                if not resolved_earlier:
                    raise ValueError(f"identity witness differs from the locked current item: {item_id}/{field}")
        if witness.get("identity_change") or witness.get("identity_or_owner_mutations"):
            raise ValueError(f"projection unexpectedly changes identity/owner: {item_id}")
        anchor = current["context_anchor"]
        if anchor not in anchors:
            raise ValueError(f"current anchor absent from generated manifests: {item_id}/{anchor}")
        anchor_lock = {"anchor": anchor, "sha256": sha256_text(anchors[anchor])}

        batch = input_row["producer_source_group"]
        if item_id in SPECIAL_IDS:
            chain_key = "r02-r04"
            a_excerpt = a_excerpts[item_id]
            reviewed_scope = c_scopes[item_id]
            evidence_refs, attachments = build_group_evidence(
                item_id, batch, docs, refs,
                [refs[f"{item_id}-dependency-{i + 1}"] for i in range(len(SPECIAL_DEPENDENCIES[item_id]))],
                common_refs,
            )
            disposition_text = "原R04共同撤挂继续有效；后出六接口A/C仅为此实际成员明确采用对应最低背景。"
            later_limits = a_excerpt
            rationale_tail = "后出A/C对该成员的专门词族接口作限域补接，不恢复本源／因果通挂，也不表示同组其余输入已获得该背景。"
            reviewed_line = table_member_row(docs["r02-r04-counter"]["text"], item_id)
            c_row = reviewed_line
            c_scope_desc = "后出六接口C完整成员段；原R04成员摘要仍另附并按原A撤挂消费。"
        else:
            chain_key = "positive-three" if batch in {"R03", "R06", "R09"} else "r02-r04"
            c_doc_key = f"{chain_key}-counter"
            a_doc_key = f"{chain_key}-adjudication"
            c_row = c_rows[item_id]
            c_scope = exact_line_scope(docs[c_doc_key]["text"], c_row, refs[c_doc_key])
            reviewed_scope = c_scope
            evidence_refs, attachments = build_group_evidence(item_id, batch, docs, refs, [], common_refs)
            a_excerpt = a_excerpts[item_id]
            disposition_text = "原C成员行及原A处置按实际来源键逐项继承；旧历史claim ID/status均不复用。"
            later_limits = c_row
            rationale_tail = "只继承A实际采用的source_key及C本成员限界；撤挂不声称穷尽查无源。"
            c_scope_desc = "原C精确成员行。"

        item_claim_ids = claims_by_item.get(item_id, [])
        mode = "reuse" if item_claim_ids else "no-additional-external"
        if item_id in SPECIAL_IDS and len(item_claim_ids) != 1:
            raise ValueError(f"later interface must add exactly one adopted external claim: {item_id}")
        if item_id not in SPECIAL_IDS and input_row["disposition"] == "retain-limited" and not item_claim_ids:
            raise ValueError(f"retained original input lacks an adopted source claim: {item_id}")
        if item_id not in SPECIAL_IDS and input_row["disposition"] == "withdraw-this-screening-link" and item_claim_ids:
            raise ValueError(f"withdrawn original input unexpectedly has a claim: {item_id}")

        original_sources = input_row["adopted_source_keys"]
        rejected_sources = input_row["withdrawn_candidate_keys"]
        original_a_doc = docs[f"{chain_key}-adjudication"]["text"]
        if a_excerpt not in (six_a_text if item_id in SPECIAL_IDS else original_a_doc):
            raise ValueError(f"member-specific A disposition text is not exact: {item_id}")
        rationale = (
            f"{item_id}；原P/C/A分组={batch}；原始状态={input_row['disposition']}；"
            f"实际采用source_keys={','.join(original_sources) or '无'}；"
            f"原撤挂candidate_keys={','.join(rejected_sources) or '无'}；"
            f"{c_scope_desc} C原行={c_row}；A明确差分={a_excerpt}；{disposition_text}{rationale_tail}"
        )
        if item_id == "NOM-001240":
            override = input_row.get("adjudication_override") or {}
            if (override.get("item_lifecycle_action") != "preserve existing deprecated/history-only; do not reactivate NOM-001240"
                    or override.get("cross_batch_dependency") != "NOM-001062"):
                raise ValueError("NOM-001240 lifecycle/cross-batch adjudication changed")
            rationale += (
                f"；历史短形差分依原A整段消费：{override.get('replacement_text', '')}；"
                "仅保留NOM-001240历史ID与用例，保持deprecated/history-only，不激活、不改owner或正式状态；"
                "NOM-001062是原A明示的批外依赖，其条目不纳入本329输入或新建本体claim。"
            )
        if item_id in OTHER_KIND_IDS:
            identity_c = docs["other-kind-counter"]["text"]
            identity_c_rows, _ = member_lines(identity_c)
            identity_row = OTHER_KIND_C_ROW if item_id == "NOM-001362" else identity_c_rows.get(item_id, "")
            identity_a_excerpt = OTHER_KIND_A_1362_EXCERPT if item_id == "NOM-001362" else OTHER_KIND_A_EXCERPT
            if not identity_row or identity_a_excerpt not in docs["other-kind-adjudication"]["text"]:
                raise ValueError(f"identity counter-review/adjudication row drifted: {item_id}")
            rationale += (
                f"；独立身份C/A已裁当前kind={current['kind']}：C={identity_row}；"
                f"A={identity_a_excerpt}。该既有差分不在本载荷重审或改写。"
            )
        local_note = cell(current.get("notes", ""))
        interp = f"当前候选items.notes（原样）={local_note}；原C成员判断={c_row}"
        if item_id == "NOM-001240":
            interp += "；本条仅为历史短形的词根义背景与既裁短称链，保持deprecated/history-only并按原A多实例限制，不移挂至NOM-001062。"
        if item_id in SPECIAL_IDS:
            interp += f"；后出六接口A采用文字={a_excerpt}"
        if item_id in OTHER_KIND_IDS:
            interp += f"；当前kind={current['kind']}依既有身份C/A维持；本外部背景screen不改该字段。"
        if item_id == "NOM-001362":
            interp += "所采外部背景仅用于‘魂’的中文语义，不作为species证据。"
        limits = f"原C/A适用限度={c_row}；后出限度={later_limits}；只保当前D758锚及本输入必要声源／条件／披露界。"
        if item_id == "NOM-001240":
            limits += " 不复活active、不更改owner、kind、锚或正式状态；批外依赖NOM-001062仅作为原A既有关系消费。"
        if item_id in OTHER_KIND_IDS:
            limits += f" 不借本外部背景改变已裁kind={current['kind']}。"
        if item_id == "NOM-001362":
            limits += " 外部魂类词义背景不证明其为物种。"
        if not item_claim_ids:
            limits += " 本组只撤本轮提出的共享外部关联；不声称该名称无其他来源，也不终结其他已列问题。"
        group: dict[str, Any] = {
            "group_id": f"M2-SCREEN-M329-{number:04d}",
            "input_ids": [f"item:{item_id}"],
            "mode": mode,
            "item_ids": [item_id],
            "required_claim_ids": sorted(item_claim_ids),
            "rationale": cell(rationale),
            "in_book_interpretation": cell(interp),
            "limits": cell(limits),
            "evidence": evidence_refs,
            "local_anchors": [anchor_lock],
            "destination": None,
            "later_translation_guidance": "仅作为中文背景及本地义界输入后续M3；不拟英语名称或英文候选。",
        }
        if item_claim_ids:
            members_claims = [claims_by_id[key] for key in item_claim_ids]
            source_ids = sorted({claim["source_id"] for claim in members_claims})
            if not source_ids:
                raise ValueError(f"adopted group lacks source registry rows: {item_id}")
            chain = CHAINS[chain_key]
            counter_ref = refs["six-counter"] if item_id in SPECIAL_IDS else refs[f"{chain_key}-counter"]
            adjudication_ref = refs["six-adjudication"] if item_id in SPECIAL_IDS else refs[f"{chain_key}-adjudication"]
            counter_task = SIX_C_TASK if item_id in SPECIAL_IDS else chain["counter_task"]
            counter_hash = counter_ref["sha256"]
            adjudication_hash = adjudication_ref["sha256"]
            chain_obj: dict[str, Any] = {
                "schema_version": 2,
                "producer": {"task_id": P_TASK, "artifact": refs["producer"]},
                "counter_review": {
                    "task_id": counter_task,
                    "artifact": counter_ref,
                    "locks_producer_sha256": P_REF["sha256"],
                },
                "adjudication": {
                    "task_id": MAIN_TASK,
                    "artifact": adjudication_ref,
                    "locks_counter_review_sha256": counter_hash,
                    "disposition": "adopted-with-limits",
                    "disposition_excerpt": SIX_A_EXCERPT if item_id in SPECIAL_IDS else chain["disposition_excerpt"],
                },
                "members": [],
            }
            if attachments:
                chain_obj["attachments"] = attachments
            member = {
                "item_id": item_id,
                "claim_ids": sorted(item_claim_ids),
                "source_ids": source_ids,
                "name_analysis_ids": [],
                "local_anchors": [anchor_lock],
                "adjudication_excerpt": a_excerpt,
                "projection_sha256": "",
                "input_ids": [f"item:{item_id}"],
                "external_claims": [],
                "reviewed_scope": reviewed_scope,
            }
            chain_obj["members"].append(member)
            group["inherited_chain"] = chain_obj
        else:
            if group["required_claim_ids"]:
                raise ValueError(f"no-additional-external group has a required claim: {item_id}")

        result.append(group)
    return result


def scoped_standard_validation(
    pipeline: Any,
    fragment: dict[str, Any],
    claim_rows: list[dict[str, str]],
    new_source_rows: list[dict[str, str]],
    items: dict[str, dict[str, str]],
    anchors: dict[str, str],
    forms: list[dict[str, str]],
    existing_sources: list[dict[str, str]],
) -> tuple[dict[str, Any], dict[str, Any]]:
    groups = fragment["dispositions"]
    all_census = pipeline.m2_external_input_census(items)
    input_ids = [group["input_ids"][0] for group in groups]
    if len(input_ids) != len(set(input_ids)) or any(key not in all_census for key in input_ids):
        raise ValueError("one or more M329 input identities are absent from the current standard census")
    local_census = {key: all_census[key] for key in input_ids}
    local_items = {key.removeprefix("item:"): items[key.removeprefix("item:")] for key in input_ids}

    merged_sources = {row["source_id"]: row for row in existing_sources}
    for row in new_source_rows:
        if row["source_id"] in merged_sources:
            raise ValueError(f"local source ID collides with the locked current registry: {row['source_id']}")
        merged_sources[row["source_id"]] = row
    all_sources = list(merged_sources.values())
    source_metadata = {row["source_id"]: row for row in all_sources}
    claim_table = {"chinese-origins": claim_rows, "name-analysis": [], "forms": forms, "dossiers": []}

    inherited_count = 0
    for group in groups:
        if "inherited_chain" not in group:
            continue
        member_map, errors = pipeline._validate_m2_external_inherited_chain(
            group,
            item_owners=local_items,
            tables=claim_table,
            source_metadata=source_metadata,
            evidence_refs={(ref["path"], ref["sha256"]) for ref in group["evidence"]},
            group_anchors={lock["anchor"]: lock["sha256"] for lock in group["local_anchors"]},
            input_anchors={},
            receipts=None,
        )
        if errors:
            raise ValueError("standard inherited-chain validation failed: " + " | ".join(errors[:8]))
        if len(member_map) != 1:
            raise ValueError(f"expected one inherited member for {group['group_id']}")
        inherited_count += len(member_map)

    with tempfile.TemporaryDirectory(prefix="m329-validation-", dir=JOB) as temp:
        tempdir = Path(temp)
        source_path = tempdir / "sources.tsv"
        write_tsv(source_path, list(pipeline.RESEARCH_SOURCE_HEADER), all_sources)
        document_path = tempdir / "screening.json"
        document_path.write_text(json.dumps(fragment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        manifest = {
            "source_critical_sha256": fragment["source_critical_sha256"],
            "screening_evidence": root_ref(document_path),
        }
        original_census = pipeline.m2_external_input_census
        pipeline.m2_external_input_census = lambda _owners: local_census
        try:
            local_report = pipeline.validate_m2_external_screening(
                manifest,
                fragment["source_critical_sha256"],
                item_owners=local_items,
                tables=claim_table,
                context_anchors=anchors,
                research_sources_path=source_path,
                receipts=None,
            )
        finally:
            pipeline.m2_external_input_census = original_census
        if not local_report.get("valid") or not local_report.get("complete"):
            raise ValueError("standard M329 scoped screening validation failed: " + " | ".join(local_report["errors"][:12]))
        if local_report["disposed_inputs"] != 329 or local_report["input_total"] != 329:
            raise ValueError("standard local census was not scoped to the exact 329 inputs")
        local_report["local_inherited_member_count"] = inherited_count

        full_report = pipeline.validate_m2_external_screening(
            manifest,
            fragment["source_critical_sha256"],
            item_owners=items,
            tables=claim_table,
            context_anchors=anchors,
            research_sources_path=source_path,
            receipts=None,
        )
    if full_report.get("valid") or full_report.get("complete"):
        raise ValueError("the M329 fragment unexpectedly passed full-pool M2 validation")
    if not any("M2 screening missing inputs" in error for error in full_report["errors"]):
        raise ValueError("full-pool validator failed for a reason other than omitted M2 inputs: " + " | ".join(full_report["errors"][:8]))
    return local_report, full_report


def validate_census_and_inputs(
    pipeline: Any,
    projection: dict[str, Any],
    current_items: dict[str, dict[str, str]],
    candidate_forms: list[dict[str, str]],
    c_docs: dict[str, dict[str, str]],
) -> tuple[dict[str, str], dict[str, dict[str, str]], dict[str, str], dict[str, dict[str, str]], dict[str, str]]:
    inputs = projection["inputs"]
    ids = [row["input_id"] for row in inputs]
    if len(ids) != 329 or len(set(ids)) != 329:
        raise ValueError("the exact 329-member projection census is not unique")
    if not set(ids) <= set(current_items):
        raise ValueError(f"current candidate items omit inputs: {sorted(set(ids) - set(current_items))[:10]}")
    full_census = pipeline.m2_external_input_census(current_items)
    if not {f"item:{item_id}" for item_id in ids} <= set(full_census):
        raise ValueError("one or more locked M329 inputs are absent from the current standard census")
    for item_id in ids:
        row = current_items[item_id]
        witness = next(value["identity_witness"] for value in inputs if value["input_id"] == item_id)
        for field in ("zh_form", "kind", "context_anchor"):
            if row[field] != witness[field]:
                resolved_earlier = (
                    item_id == "NOM-001362" and field == "kind"
                    and witness[field] == "species" and row[field] == "other"
                )
                if not resolved_earlier:
                    raise ValueError(f"current owner mismatch: {item_id}/{field}")
        if row["research_status"] == "deprecated" or row["source_status"] == "source-question":
            entry = next(value for value in inputs if value["input_id"] == item_id)
            override = entry.get("adjudication_override") or {}
            preserved_historical = (
                item_id == "NOM-001240"
                and row["research_status"] == "deprecated"
                and row["source_status"] == "clean"
                and not row.get("canonical_owner_id", "")
                and override.get("kind") == "historical-short-form-constraint"
                and override.get("item_lifecycle_action") == "preserve existing deprecated/history-only; do not reactivate NOM-001240"
                and override.get("cross_batch_dependency") == "NOM-001062"
                and entry.get("historical_claims_are_not_reactivated") is True
            )
            if not preserved_historical:
                raise ValueError(f"current active owner is unusable for this batch: {item_id}")

    c1_text = c_docs["positive-three-counter"]["text"]
    c2_text = c_docs["r02-r04-counter"]["text"]
    c1_rows, _ = member_lines(c1_text)
    c2_rows, _ = member_lines(c2_text)
    expected_c1 = {row["input_id"] for row in inputs if row["producer_source_group"] in {"R03", "R06", "R09"}}
    expected_c2 = {row["input_id"] for row in inputs if row["producer_source_group"] in {"R02", "R04"}}
    if set(c1_rows) != expected_c1 or set(c2_rows) != expected_c2:
        raise ValueError("original counter-review member tables do not exactly map this projection")
    precise_ids = {row["input_id"] for row in inputs if row["producer_source_group"] != "R04" or row["disposition"] != "withdraw-this-screening-link"}
    summary_ids = {row["input_id"] for row in inputs if row["producer_source_group"] == "R04" and row["disposition"] == "withdraw-this-screening-link"}
    if len(precise_ids) != 270 or len(summary_ids) != 59 or precise_ids | summary_ids != set(ids) or precise_ids & summary_ids:
        raise ValueError(f"C exact-row/summary split drifted: precise={len(precise_ids)}, summary={len(summary_ids)}")
    c_rows = {**c1_rows, **c2_rows}
    for item_id in ids:
        if item_id not in c_rows:
            raise ValueError(f"original C row/summary missing: {item_id}")

    anchors = load_anchors()
    c_scopes: dict[str, dict[str, Any]] = {}
    c1_ref = c_docs["positive-three-counter"]
    c2_ref = c_docs["r02-r04-counter"]
    for row in inputs:
        item_id = row["input_id"]
        if item_id in SPECIAL_IDS:
            continue
        batch_key = "positive-three" if row["producer_source_group"] in {"R03", "R06", "R09"} else "r02-r04"
        artifact = c1_ref if batch_key == "positive-three" else c2_ref
        c_scopes[item_id] = exact_line_scope(
            c_docs[f"{batch_key}-counter"]["text"], c_rows[item_id], artifact
        )
    for item_id in SPECIAL_IDS:
        heading = {
            "NOM-001164": "### 1. NOM-001164",
            "NOM-001614": "### 2. NOM-001614",
            "NOM-001734": "### 3. NOM-001734",
            "NOM-001962": "### 4. NOM-001962",
        }[item_id]
        c_scopes[item_id] = section_scope(c_docs["six-counter"]["text"], heading, SIX_C)
    return c_rows, current_items, anchors, c_scopes, {row["form_id"]: row for row in candidate_forms}


def build_a_excerpt_map(projection: dict[str, Any], docs: dict[str, dict[str, str]]) -> tuple[dict[str, str], dict[str, str]]:
    excerpts: dict[str, str] = {}
    for item in projection["inputs"]:
        item_id = item["input_id"]
        group = item["producer_source_group"]
        if item_id in SPECIAL_IDS:
            excerpts[item_id] = extract_a_row(docs["six-adjudication"]["text"], f"| {item_id} ")
            continue
        if group == "R03":
            excerpt = "采用 C 的 H、H3、Y、G 分层及 R03 表逐行结论。"
            a_text = docs["positive-three-adjudication"]["text"]
        elif group == "R06":
            excerpt = "采用 C 的 D、Z、R、T、X 各键及 R06 表逐项处置。"
            a_text = docs["positive-three-adjudication"]["text"]
        elif group == "R09":
            excerpt = "采用 C 的 R09 表全部 80 项处置。"
            a_text = docs["positive-three-adjudication"]["text"]
        elif group == "R02":
            excerpt = "接受 C 逐成员表的全部 26 项及每行限制。"
            a_text = docs["r02-r04-adjudication"]["text"]
        elif group == "R04" and item["disposition"] == "retain-limited":
            excerpt = "本源〈根本／起源〉有限背景仅挂：NOM-001150、001152、001185、001207、001240、001414、001239、001241、001256、001258、001261、001612。"
            a_text = docs["r02-r04-adjudication"]["text"]
        else:
            excerpt = "R04 其余 59 项按 C 全表撤掉这两条辞书关联。"
            a_text = docs["r02-r04-adjudication"]["text"]
        if excerpt not in a_text:
            raise ValueError(f"exact A disposition excerpt is missing for {item_id}: {excerpt}")
        excerpts[item_id] = excerpt
    batch_excerpts = {key: chain["disposition_excerpt"] for key, chain in CHAINS.items()}
    return excerpts, batch_excerpts


def make_fragment(pipeline: Any, groups: list[dict[str, Any]]) -> dict[str, Any]:
    critical_sha = sha256_file(CRITICAL)
    return {
        "schema_version": 2,
        "source_critical_sha256": critical_sha,
        "input_locks": list(pipeline.M2_EXTERNAL_INPUT_LOCKS),
        "tp_source_migration": {
            "from_critical_sha256": pipeline.M2_EXTERNAL_TP_CRITICAL,
            "to_critical_sha256": critical_sha,
            "rationale": "承接TP由AF047迁至当前D758定本的既有construction状态；本片段只有329个NOM输入，不重做TP或TP/N0研究。",
            "evidence": [root_ref(CRITICAL)],
        },
        "prior_snapshot": None,
        "dispositions": groups,
        "notes": (
            "仅覆盖middle-positive-three232与middle-r02-r04-97的329个指定输入；270个输入映射原C成员行，"
            "59个输入映射原R04共同撤挂成员行。四个实际在本图中的接口按后出独立C/A限域补接。"
            "本fragment不是全池PROJECT、formal assembly或M2 acceptance；负向撤挂不表示穷尽无源。"
        ),
    }


def handoff_text(
    projection: dict[str, Any],
    claims: list[dict[str, str]],
    sources: list[dict[str, str]],
    fragment: dict[str, Any],
    local_report: dict[str, Any],
    full_report: dict[str, Any],
    output_hashes: dict[str, str],
) -> str:
    modes = Counter(group["mode"] for group in fragment["dispositions"])
    batch_counts = Counter(row["producer_source_group"] for row in projection["inputs"])
    claim_last = CLAIM_START + len(claims) - 1
    c1 = CHAINS["positive-three"]
    c2 = CHAINS["r02-r04"]
    groups_by_id = {group["group_id"]: group for group in fragment["dispositions"]}
    identity_review_members = ", ".join(
        f"{group_id}({','.join(groups_by_id[group_id]['item_ids'])})"
        for group_id in local_report["identity_review_group_ids"]
    ) or "无"
    lines = [
        "# M329 M2 payload handoff",
        "",
        "由本job的 [generate_payload.py](generate_payload.py) 按锁定投影和原P/C/A重建；仅为当前PROJECT后续装配的局部载荷，不是正式合并或M2接受。",
        "",
        "## 覆盖与编号",
        "",
        f"- 输入：{len(fragment['dispositions'])}项唯一NOM；R03/R06/R09={batch_counts['R03'] + batch_counts['R06'] + batch_counts['R09']}，R02={batch_counts['R02']}，R04={batch_counts['R04']}。原C/C/A处置为保留165、撤挂164；四个后出六接口结论将原R04中的四项改为有界背景采用，最终本fragment为reuse={modes['reuse']}、no-additional-external={modes['no-additional-external']}。",
        "- 原审范围：270个输入有原C成员行；R04其余59个按C共同撤挂表中实际包含该ID的成员行消费。每组锁定原C精确行/范围及SHA；四接口另锁六接口C完整成员段，同时保留原R04 C/A摘要与明确撤挂。",
        f"- 新外部claims：{len(claims)}行，`ZHOR-{CLAIM_START:06d}`–`ZHOR-{claim_last:06d}`；其中原C/A已采用源键198行、后出六接口对图内四项补接4行。所有`evidence_receipt_id`留空；当前PROJECT仍需审理并绑定。",
        f"- 新来源登记候选：{len(sources)}行，`SRC-M2-M329-001`–`SRC-M2-M329-{len(sources):03d}`。Wikisource固定版、CBETA《释氏六帖》具体汉文文本、中文术语页面均按实际来源类型/版本/访问日限界；SRC-MOE-REVISED沿用现有只读行。",
        f"- 组号：`M2-SCREEN-M329-0001`–`M2-SCREEN-M329-{len(fragment['dispositions']):04d}`。本fragment不含姓名分析；根合并时需按当前表重算members投影。",
        "",
        "## 锁定审裁链",
        "",
        f"- 原生产P `{P_TASK}`：`{P_REF['path']}` SHA256 `{P_REF['sha256']}`。",
        f"- R03/R06/R09：C `{c1['counter_task']}` `{c1['counter']['path']}` SHA256 `{c1['counter']['sha256']}`；A `{MAIN_TASK}` `{c1['adjudication']['path']}` SHA256 `{c1['adjudication']['sha256']}`。",
        f"- R02/R04：C `{c2['counter_task']}` `{c2['counter']['path']}` SHA256 `{c2['counter']['sha256']}`；A `{MAIN_TASK}` `{c2['adjudication']['path']}` SHA256 `{c2['adjudication']['sha256']}`。",
        f"- 四个已在本图的接口：后出独立C `{SIX_C_TASK}` `{SIX_C['path']}` SHA256 `{SIX_C['sha256']}`；A `{MAIN_TASK}` `{SIX_A['path']}` SHA256 `{SIX_A['sha256']}`。仅NOM-001164/001614/001734/001962使用该差分；TP-067/178不进入本载荷。",
        "- 四接口的相关依赖C/A锁作为原链附件；旧五衰仅继承原已接受ZHOR-006815所支持的寿尽母题，不宣称本轮重访CBETA正文。",
        "",
        "## 局部标准校验",
        "",
        f"- 当前items/forms、D758及paragraph manifest均按声明SHA锁定；329个输入及其锚在当前标准census中。本载荷不改身份或owner字段；标准校验按正式／repair历史见证与当前候选差异标出{len(local_report['identity_review_group_ids'])}个身份审查组：{identity_review_members}。NOM-001150/001200/001362/001363附其既有独立身份P/C/A，NOM-001240按本批A保deprecated/history-only；这些既裁差分不由本screen重新签审，正式PROJECT仍须按实际范围绑定。局部`validate_m2_external_screening`：valid={str(local_report['valid']).lower()}，complete={str(local_report['complete']).lower()}，{local_report['disposed_inputs']}/{local_report['input_total']}项；继承成员链={local_report['local_inherited_member_count']}。",
        f"- 全池校验仍不完整：valid={str(full_report['valid']).lower()}，complete={str(full_report['complete']).lower()}；本载荷只给出{full_report['disposed_inputs']}/{full_report['input_total']}项，尚缺{full_report['input_total'] - full_report['disposed_inputs']}项。此处不是M2通过或PROJECT签收。",
        "- 没有新外查、TP/N0复筛或全负向反审；撤挂只表示本批本次泛挂不采用，不声称没有其他来源。",
        "",
        "## 主要载荷哈希",
        "",
        f"- projection `{EXPECTED[PROJECTION]}`",
        f"- items `{EXPECTED[ITEMS]}`；forms `{EXPECTED[FORMS]}`；candidate sources `{EXPECTED[BASE_SOURCES]}`",
        f"- pipeline `{EXPECTED[PIPELINE]}`；current critical `{EXPECTED[CRITICAL]}`；paragraph manifest `{EXPECTED[PARAGRAPHS]}`",
        f"- chinese-origins.tsv `{output_hashes['origins']}`",
        f"- sources.tsv `{output_hashes['sources']}`",
        f"- input-dispositions.fragment.json `{output_hashes['fragment']}`",
        "",
        "生产、反审与裁定身份只按每份锁定原P/C/A链记录；本handoff不补写当前helper UUID，不代签owner，也不生成receipt。",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    for path, expected in EXPECTED.items():
        require_hash(path, expected)
    if not JOB.resolve().is_relative_to(ROOT.resolve() / "build/cli-construction"):
        raise ValueError("job output directory is outside the authorized construction build tree")

    pipeline = load_pipeline()
    projection = load_json(PROJECTION)
    expected_batches = {"middle-positive-three232", "middle-r02-r04-97"}
    lock_batch_ids = {row["batch_id"] for row in projection["locks"]["batches"]}
    if lock_batch_ids != expected_batches or projection["scope"].get("other_batches_included") is not False:
        raise ValueError("mechanical projection scope differs from the authorized two-batch input")
    docs, refs = read_locked_docs()

    item_header, item_rows = read_tsv(ITEMS)
    forms_header, form_rows = read_tsv(FORMS)
    source_header, existing_sources = read_tsv(BASE_SOURCES)
    if item_header != list(pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]):
        raise ValueError("candidate items header differs from the standard schema")
    if forms_header != list(pipeline.NOMENCLATURE_TABLE_SCHEMAS["forms"]):
        raise ValueError("candidate forms header differs from the standard schema")
    if source_header != list(pipeline.RESEARCH_SOURCE_HEADER):
        raise ValueError("candidate source registry header differs from the standard schema")
    current_items = {row["item_id"]: row for row in item_rows}
    if len(current_items) != len(item_rows):
        raise ValueError("duplicate item owner in current candidate")
    current_forms = {row["form_id"]: row for row in form_rows}
    if len(current_forms) != len(form_rows):
        raise ValueError("duplicate form ID in current candidate")

    c_rows, current_items, anchors, c_scopes, _ = validate_census_and_inputs(
        pipeline, projection, current_items, form_rows, docs
    )
    c1_text = docs["positive-three-counter"]["text"]
    c2_text = docs["r02-r04-counter"]["text"]
    c_rows.update({item["input_id"]: table_member_row(docs["r02-r04-counter"]["text"], item["input_id"]) for item in projection["inputs"] if item["input_id"] in SPECIAL_IDS})

    a_excerpts, _ = build_a_excerpt_map(projection, docs)
    source_evidence = {row["source_key"]: row for row in projection["source_registry_projection"]["source_evidence"]}
    new_source_rows, source_ids = build_new_sources(projection, existing_sources, docs)

    original_claims, claims_by_item = build_original_claims(
        projection, current_items, c_rows, a_excerpts, source_evidence, source_ids
    )
    a_rows = {item_id: a_excerpts[item_id] for item_id in SPECIAL_IDS}
    interface_claims, interface_a_excerpts, interface_scopes = build_interface_claims(
        current_items, docs, a_rows, c_scopes, CLAIM_START + len(original_claims)
    )
    if set(interface_a_excerpts) != SPECIAL_IDS or set(interface_scopes) != SPECIAL_IDS:
        raise ValueError("later interface C/A is incomplete for this projection")
    all_claims = original_claims + interface_claims
    if len(all_claims) != 202 or CLAIM_START + len(all_claims) - 1 > CLAIM_END:
        raise ValueError(f"expected 202 local new claim IDs within reserved range, found {len(all_claims)}")
    if [row["claim_id"] for row in all_claims] != [f"ZHOR-{value:06d}" for value in range(CLAIM_START, CLAIM_START + len(all_claims))]:
        raise ValueError("ZHOR IDs are not contiguous within the reserved range")
    if any(row["evidence_receipt_id"] or row["status"] != "supported" for row in all_claims):
        raise ValueError("new claims must remain supported from locked P/C/A with blank current receipt IDs")
    for row in interface_claims:
        claims_by_item.setdefault(row["item_id"], []).append(row["claim_id"])
    claims_by_id = {row["claim_id"]: row for row in all_claims}
    if len(claims_by_id) != len(all_claims):
        raise ValueError("duplicate current claim IDs")

    # New source rows use local IDs; all other adopted rows reuse the exact
    # existing SRC-MOE-REVISED record from the locked current registry.
    new_source_ids = {row["source_id"] for row in new_source_rows}
    used_source_ids = {row["source_id"] for row in all_claims}
    current_source_ids = {row["source_id"] for row in existing_sources}
    if not used_source_ids <= current_source_ids | new_source_ids:
        raise ValueError(f"claims have unresolved sources: {sorted(used_source_ids - current_source_ids - new_source_ids)}")

    # All added sources, facts, and access dates must be visible in a locked C
    # or in the already accepted, explicitly inherited five-decays chain.
    all_chain_text = "\n".join(doc["text"] for doc in docs.values())
    new_source_rows_by_id = {row["source_id"]: row for row in new_source_rows}
    for claim in all_claims:
        if claim["source_id"] in new_source_ids:
            source_locator = new_source_rows_by_id[claim["source_id"]]["locator"]
            locator_urls = extract_urls(source_locator)
            if not locator_urls or not any(url in all_chain_text for url in locator_urls):
                raise ValueError(f"new source locator is not in the consumed P/C/A: {claim['item_id']}")

    common_refs = [
        fixed_ref(root_ref(PROJECTION)),
        fixed_ref(root_ref(ITEMS)),
        fixed_ref(root_ref(FORMS)),
        fixed_ref(root_ref(CRITICAL)),
        fixed_ref(root_ref(PARAGRAPHS)),
        fixed_ref(root_ref(SOURCE_UNITS)),
    ]
    groups = make_groups(
        projection, docs, refs, current_items, anchors, c_rows, c_scopes,
        a_excerpts, claims_by_item, claims_by_id, common_refs,
    )
    inherited_tables = {"chinese-origins": all_claims, "name-analysis": []}
    source_metadata = {row["source_id"]: row for row in [*existing_sources, *new_source_rows]}
    for group in groups:
        chain = group.get("inherited_chain")
        if not chain:
            continue
        for member in chain["members"]:
            member_projection = pipeline._m2_external_inherited_member_projection(
                group, member, tables=inherited_tables, source_metadata=source_metadata
            )
            member["projection_sha256"] = pipeline.canonical_payload_sha256(member_projection)
    fragment = make_fragment(pipeline, groups)

    origins_header = list(pipeline.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"])
    sources_header = list(pipeline.RESEARCH_SOURCE_HEADER)
    scoped_report, full_report = scoped_standard_validation(
        pipeline, fragment, all_claims, new_source_rows, current_items,
        anchors, form_rows, existing_sources,
    )

    for row in all_claims:
        if set(row) != set(origins_header) or any("\t" in value or "\n" in value or "\r" in value for value in row.values()):
            raise ValueError(f"claim row does not satisfy the exact TSV contract: {row.get('claim_id')}")
    for row in new_source_rows:
        if set(row) != set(sources_header) or any("\t" in value or "\n" in value or "\r" in value for value in row.values()):
            raise ValueError(f"source row does not satisfy the exact TSV contract: {row.get('source_id')}")

    PAYLOAD.mkdir(parents=True, exist_ok=True)
    origins_path = PAYLOAD / "chinese-origins.tsv"
    sources_path = PAYLOAD / "sources.tsv"
    fragment_path = PAYLOAD / "input-dispositions.fragment.json"
    write_tsv(origins_path, origins_header, all_claims)
    write_tsv(sources_path, sources_header, new_source_rows)
    fragment_path.write_text(json.dumps(fragment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    output_hashes = {
        "origins": sha256_file(origins_path),
        "sources": sha256_file(sources_path),
        "fragment": sha256_file(fragment_path),
    }
    handoff = handoff_text(projection, all_claims, new_source_rows, fragment, scoped_report, full_report, output_hashes)
    (JOB / "handoff.md").write_text(handoff, encoding="utf-8")

    print(json.dumps({
        "outputs": {
            "origins": str(origins_path),
            "sources": str(sources_path),
            "fragment": str(fragment_path),
            "handoff": str(JOB / "handoff.md"),
        },
        "inputs": len(groups),
        "precise_original_C_members": 270,
        "summary_original_C_members": 59,
        "claims": len(all_claims),
        "claim_id_range": [all_claims[0]["claim_id"], all_claims[-1]["claim_id"]],
        "sources": len(new_source_rows),
        "source_id_range": [new_source_rows[0]["source_id"], new_source_rows[-1]["source_id"]],
        "mode_counts": dict(Counter(group["mode"] for group in groups)),
        "scoped_standard_valid": scoped_report["valid"],
        "scoped_standard_complete": scoped_report["complete"],
        "scoped_inherited_member_count": scoped_report["local_inherited_member_count"],
        "scoped_identity_review_groups": len(scoped_report["identity_review_group_ids"]),
        "full_pool_valid": full_report["valid"],
        "full_pool_complete": full_report["complete"],
        "full_pool_input_total": full_report["input_total"],
        "full_pool_missing_inputs": full_report["input_total"] - full_report["disposed_inputs"],
        "full_pool_errors": full_report["errors"][:2],
        "sha256": output_hashes,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
