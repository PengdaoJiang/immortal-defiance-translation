#!/usr/bin/env python3
"""Build the last-24 M2 fragment from locked, already-adjudicated project inputs."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import tempfile
import types
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[4]
JOB = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

FROZEN_PIPELINE = "build/cli-construction/legacy-assets-G-consumer-counter-20261004-a/job-01/evidence/mainline-before.py"
PIPELINE_HASH = "FAE7B1BED207134FA1D0E07C92F3A2BC2F800C10ECF68C01983A4572855FD07B"
LIVE_MAINLINE_HASH = "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294"
JISI_A_EXCERPT = "采用C的" + chr(96) + "accept_limited" + chr(96) + "及其分层表达"

frozen_bytes = (ROOT / FROZEN_PIPELINE).read_bytes()
if hashlib.sha256(frozen_bytes).hexdigest().upper() != PIPELINE_HASH:
    raise SystemExit("preserved FAE7 validation pipeline lock drift")
live_bytes = (ROOT / "scripts/novel_pipeline.py").read_bytes()
if hashlib.sha256(live_bytes).hexdigest().upper() != LIVE_MAINLINE_HASH:
    raise SystemExit("live mainline changed since the read-only version check")
p = types.ModuleType("novel_pipeline_locked_fae7")
p.__file__ = str(ROOT / "scripts/novel_pipeline.py")
sys.modules[p.__name__] = p
exec(compile(frozen_bytes, str(ROOT / FROZEN_PIPELINE), "exec"), p.__dict__)

CANDIDATE = "build/staging/m2-external-20261004-current-candidate/nomenclature"
SOCIAL = "build/cli-construction/root-m2-three-social-projection-20261004-b"
EIGHTEEN = "build/cli-construction/root-m2-eighteen-known-projection-20261004-b"
RUNTIME = "build/cli-construction/resume-m2-runtime-identity-20261004-e/job-01"

LOCKS: dict[str, str] = {
    FROZEN_PIPELINE: PIPELINE_HASH,
    "scripts/pipeline_governance.py": "29B559D8D9FB5022A5B62986FAEA0AF25A8AB0039FE5F4D097386F96D09D14AC",
    "scripts/m2_recall_projection.py": "BE4A0F11186A5F2E89D4AC2F9E91B11CBF03BFFE34D279656FC33CC825BE5775",
    f"{CANDIDATE}/items.tsv": "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF",
    f"{CANDIDATE}/forms.tsv": "4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04",
    f"{CANDIDATE}/chinese-origins.tsv": "A351AEB5D7B9C7F6B3AEC1C4986D6C9FE576DDE3B1E1F5ED950FF6B7287A22C1",
    f"{CANDIDATE}/name-analysis.tsv": "FAA46258EA412F82A0651BF4C9D2702541B547ED0E4CD95E88F7E557E9623A8C",
    "data/research/sources.tsv": "E546C05DE99EA08F48C4BF4BAA974474D565754E0E9A4E2A577AF5DCAB41CE66",
    "data/governance/task-receipts.tsv": "878894B9C11FE09E1465E2268CD3252CA0560E20B49CD81A71FC543386852E3A",
    "build/manifests/paragraphs.jsonl": "86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB",
    "build/manifests/source-units.jsonl": "8DCBAE75A03321343D21F290B8DA3E9B5262866D620DCB47FC9A3C8D095E9E20",
    "build/zh-critical.txt": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
    f"{SOCIAL}/chinese-origins.tsv": "9DAD828803495F66B2B161B173DF4B02518C1476F7AEE7403ECB1008A42AD926",
    f"{SOCIAL}/sources.tsv": "14F9DF23292EBE664F952C15C41D376591E2DECD9F43B130D6BC016DD6F3C52E",
    "data/nomenclature/discovery/r1-20261004-three-social-idioms.assembly-input.json": "4E2898D6192017047C45E8113C167084AA3E06F273A1DE4D52354369B5AB5C55",
    f"{EIGHTEEN}/chinese-origins.tsv": "69CC1DCC034FF2A874631C013F4D3BB044C5F8BE711FBB7D31CE4295B5300D57",
    f"{EIGHTEEN}/sources.tsv": "059167209970C5103D8924EBA82A1C56D2154DE5B2FB28ED79DEC82EB4A4786A",
    f"{EIGHTEEN}/allocation.json": "9DAFBBD589F4DF0AC4F6C95C6DDEEC3724B3E9326B629F1130D170D0717A73F8",
    f"{RUNTIME}/runtime-witnesses.json": "1C3889C74F83A65FFABEBE5268D711F0FD5E7428F72EF4C027E257E3287DAB8E",
    "data/nomenclature/discovery/r1-20261004-residual-interfaces.mapping-input.json": "F5AA6FA8FBBBBBF858544924B63198CB14203F05F81A00D516D29C466DB92B8F",
}

ARTIFACTS: dict[str, tuple[str, str]] = {
    "social_p": ("data/nomenclature/discovery/r1-20260920-three-social-idioms.producer.md", "2E43410D12A87F8641640654511C95F6C0A2BE534F693A131441DA7C6B416C91"),
    "social_c": ("data/nomenclature/discovery/r1-20260920-three-social-idioms.counter-review.md", "44D65F3A72681FFF61E07F2480A3E98618ABBDD51075E8296C9E5F17AE9AECCF"),
    "social_a": ("data/nomenclature/discovery/r1-20261003-three-social-idioms.adjudication.md", "2FEFABB459F03949807F653480AE70B449BA00F08DD2790551277D66B11777BF"),
    "seven_p": ("data/nomenclature/discovery/r1-20261003-seven-new-idioms.producer.md", "BCE147528B70C26ADF0A26EABEB1D805E7414D20EBEC8382FE0225FBB1C2A28E"),
    "seven_c": ("data/nomenclature/discovery/r1-20261003-seven-new-idioms.counter-review.md", "E09859418AF60DC5F1E0BD9B17739ABAB732A510E10FB7C46FC25D39D9FD7A8E"),
    "seven_a": ("data/nomenclature/discovery/r1-20261003-seven-new-idioms.adjudication.md", "66277DF463C0977EBEABD804F495D97D8D35E079BC1C56220FB66062E7542032"),
    "eleven_p": ("data/nomenclature/discovery/r1-20261003-eleven-found-cultural-inputs.producer.md", "8A6FC6969DFA31EB4AD7C8AABEE9F59ADBAA7A4C871E4BD43F7A1163BA314739"),
    "eleven_c": ("data/nomenclature/discovery/r1-20261003-eleven-found-cultural-inputs.counter-review.md", "74E68F64EDFA41FB64C3A09792CFCE2A8EA5EA31580C2DC8769994AA48C50C70"),
    "eleven_a": ("data/nomenclature/discovery/r1-20261003-eleven-found-cultural-inputs.adjudication.md", "886CB3ED29B7E24988717D835F1D9D39E76E4C1E62FB6EA670E0C88E5145B4EF"),
    "five_p": ("data/nomenclature/discovery/r1-20261004-five-local-gaps.producer.md", "FCC9E63C0794BDA09682F4EC2E8214714CE37C885178317B518BC25696413B53"),
    "five_c": ("data/nomenclature/discovery/r1-20261004-five-local-gaps.counter-review.md", "23E742B588E97755223A78E6AFA860FAAC738984A7E288490983B3024CCDF73B"),
    "five_a": ("data/nomenclature/discovery/r1-20261004-five-local-gaps.adjudication.md", "13FA8C51A8E5C956C5C9610DFF4B9888E58EF8AB7CABE5C59640B0A909FFC6E4"),
    "tail_p": ("data/nomenclature/discovery/r1-20261004-items-3318-3337-external-screening.successor.md", "CD3028BBFEA9B929579B3DA9BE27C3778C60F7B809BE809EC3B25020100805B0"),
    "jisi_c": ("data/nomenclature/discovery/r1-20261004-jisi3336.counter-review.md", "DAB1303D0C032DC2B2479F7926726FEB7DD32B67373F6131C4AC5265D234541C"),
    "jisi_a": ("data/nomenclature/discovery/r1-20261004-jisi3336.adjudication.md", "370D6C9DBC44BB63B7AC4858B23BE208C94B3BC1CEB75A369D8B2A7A18C26A87"),
    "other_kind_p": ("data/nomenclature/discovery/r1-20261004-other-kind-form.producer.md", "9309935D76AC0161C087E2D93C37392018F9FAA03AB083E6AE2F81F2C1E4047C"),
    "other_kind_c": ("data/nomenclature/discovery/r1-20261004-other-kind-form.counter-review.md", "B3E0AB7B20D898E402985C77D573E2AD3B340D45B9426BD6E3067A128B190DE2"),
    "other_kind_a": ("data/nomenclature/discovery/r1-20261004-other-kind-form.adjudication.md", "322230770A71B299316AFE9CECF04AADB2AB89378BDF92C3D9FC53732D612FE4"),
    "retirement_c": ("data/nomenclature/discovery/r1-20261004-bounded-exclusions.counter-review.md", "CB43D47E864333A0632F14BFB0A37137EC070E022CCF1CB5624F1B5062CEC7DD"),
    "retirement_a": ("data/nomenclature/discovery/r1-20261004-bounded-exclusions.adjudication.md", "80DF839E555D2A01B01CF68F47EF5AA9D3BAEB53135379A99B20A87A4D5AA519"),
    "terminal_a": ("data/nomenclature/discovery/r1-20260919-terminal-rework.adjudication.md", "93897E6C943309FA904ED6F0475B66F2CF716BD6D227507B3B475DC632799CDD"),
}

CHAIN_SPECS: dict[str, dict[str, Any]] = {
    "social": {
        "producer_task": "/root/r1_n0_530_541_counter", "producer_artifact": "social_p",
        "counter_task": "/root/r1_n1_seven_counter", "counter_artifact": "social_c",
        "adjudicator_task": "01a1012c-710c-72e2-8fe3-efebbfe8ef65", "adjudicator_artifact": "social_a",
        "runtime_key": "three-social", "disposition_excerpt": "严格限于下列锁定的三项完整中文 N1",
        "chain_rationale": "仅承接已裁三项完整中文N1；其未决来源问题和当地语气限制随组保留。",
    },
    "seven": {
        "producer_task": "01a1024e-f7dd-7740-9a09-c86011f61ed8", "producer_artifact": "seven_p",
        "counter_task": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85", "counter_artifact": "seven_c",
        "adjudicator_task": "01a1026b-4562-7352-ada4-fdc7ab67ba9c", "adjudicator_artifact": "seven_a",
        "runtime_key": "seven", "disposition_excerpt": "七项实质中文结论均可采用",
        "chain_rationale": "承接七项A裁：两处限改仅落实A列差分；其余结论和每项来源资格、书内边界均逐项带入。",
    },
    "eleven": {
        "producer_task": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85", "producer_artifact": "eleven_p",
        "counter_task": "01a10273-4dfc-7061-bbf3-6666f4e45d76", "counter_artifact": "eleven_c",
        "adjudicator_task": "01a10280-d839-70d2-bf1e-8dddb3b4b5b0", "adjudicator_artifact": "eleven_a",
        "runtime_key": "eleven", "disposition_excerpt": "九项采用、两项限改、零项返工",
        "chain_rationale": "承接十项有外源的逐项A裁；雕虫小技和无情之道只消费A明定限改。青霖之血另按A/C的有界无新增外源处置。",
    },
    "five": {
        "producer_task": "01a10323-a062-7ff0-8738-6b262906a341", "producer_artifact": "five_p",
        "counter_task": "01a1033a-17f6-7e72-88e6-12cf5813cd46", "counter_artifact": "five_c",
        "adjudicator_task": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85", "adjudicator_artifact": "five_a",
        "disposition_excerpt": "五项已具可供正式挂接的有界文学处置",
        "chain_rationale": "仅承接月华、七剑题名的两项有限正向外源；不把另三项残余或十六项已装配退出带入本组。",
    },
    "jisi": {
        "producer_task": "01a102eb-9cfd-7e52-a92b-2c9d62d1ed19", "producer_artifact": "tail_p",
        "counter_task": "01a1042b-7c14-7322-a4d3-b713adc822b7", "counter_artifact": "jisi_c",
        "adjudicator_task": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85", "adjudicator_artifact": "jisi_a",
        "disposition_excerpt": JISI_A_EXCERPT,
        "chain_rationale": "新窄A/C覆盖残余映射的旧祭祀措辞；仅复用祭神祀祖基础义，书内职衔、族属、职分连续和献身对象按新裁限界。",
    },
}

ITEM_SPECS: list[dict[str, Any]] = [
    {"item_id": "NOM-003338", "chain": "social", "scope": "social-false", "member_key": "SSI-N1-FALSEDRAGON"},
    {"item_id": "NOM-003339", "chain": "social", "scope": "social-near", "member_key": "SSI-N1-NEARMOON"},
    {"item_id": "NOM-003340", "chain": "social", "scope": "social-rice", "member_key": "SSI-N1-RICE"},
    {"item_id": "NOM-003341", "chain": "seven", "scope": "seven-row", "ordinal": 1},
    {"item_id": "NOM-003342", "chain": "seven", "scope": "seven-row", "ordinal": 2},
    {"item_id": "NOM-003343", "chain": "seven", "scope": "seven-row", "ordinal": 3},
    {"item_id": "NOM-003344", "chain": "seven", "scope": "seven-row", "ordinal": 4},
    {"item_id": "NOM-003345", "chain": "seven", "scope": "seven-row", "ordinal": 5},
    {"item_id": "NOM-003346", "chain": "seven", "scope": "seven-row", "ordinal": 6},
    {"item_id": "NOM-003347", "chain": "seven", "scope": "seven-row", "ordinal": 7},
    {"item_id": "NOM-003348", "chain": "eleven", "scope": "eleven-section", "ordinal": 1},
    {"item_id": "NOM-003349", "chain": "eleven", "scope": "eleven-section", "ordinal": 2},
    {"item_id": "NOM-003350", "chain": "eleven", "scope": "eleven-section", "ordinal": 3},
    {"item_id": "NOM-003351", "chain": "eleven", "scope": "eleven-section", "ordinal": 4},
    {"item_id": "NOM-003352", "chain": "eleven", "scope": "eleven-section", "ordinal": 5},
    {"item_id": "NOM-003353", "chain": "eleven", "scope": "eleven-section", "ordinal": 6},
    {"item_id": "NOM-003354", "chain": "eleven", "scope": "eleven-section", "ordinal": 7},
    {"item_id": "NOM-003355", "chain": "eleven", "scope": "eleven-section", "ordinal": 8},
    {"item_id": "NOM-003356", "chain": "eleven", "scope": "eleven-section", "ordinal": 9},
    {"item_id": "NOM-003357", "chain": "eleven", "scope": "eleven-section", "ordinal": 10},
    {"item_id": "NOM-003358", "chain": "eleven", "scope": "eleven-section", "ordinal": 11, "no_external": True},
    {"item_id": "NOM-000698", "chain": "five", "scope": "five-section", "ordinal": 1},
    {"item_id": "NOM-001109", "chain": "five", "scope": "five-section", "ordinal": 2, "identity_change": True},
    {"item_id": "NOM-003336", "chain": "jisi", "scope": "whole-jisi"},
]

RESIDUAL_SOURCES: list[dict[str, str]] = [
    {
        "source_id": "SRC-M2-LAST24-001", "tier": "authoritative-reference", "language": "zh",
        "source_kind": "dictionary", "authority_level": "institutional",
        "title": "《重編國語辭典修訂本》月華条", "publisher_or_owner": "臺灣教育部",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=164562&la=1&powerMode=0",
        "accessed_at": "2026-10-04", "allowed_use": "仅支持月光及月晕周围彩色云气的普通辞义作为名称背景。",
        "notes": "锁定C/A已核的辞书页；不支持小说毒性材料、发光、月神、作者取材或有意反讽。",
    },
    {
        "source_id": "SRC-M2-LAST24-002", "tier": "authoritative-reference", "language": "zh",
        "source_kind": "institutional-reference", "authority_level": "institutional",
        "title": "彰化县公共图书馆馆藏目录《七劍下天山》（书目ID198287）",
        "publisher_or_owner": "彰化县公共图书馆",
        "locator": "https://library.toread.bocach.gov.tw/webpac_rwd/content.cfm?mid=198287",
        "accessed_at": "2026-10-04", "allowed_use": "仅支持目录所载书名、梁羽生署名及所查1997版本；题名回声保持可能性。",
        "notes": "不证明初版年、作者借用、确定互文、情节相似或小说内固定术名。",
    },
    {
        "source_id": "SRC-M2-LAST24-003", "tier": "authoritative-reference", "language": "zh",
        "source_kind": "dictionary", "authority_level": "institutional",
        "title": "《重編國語辭典修訂本》祭祀条", "publisher_or_owner": "臺灣教育部",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=88912&la=0&powerMode=0",
        "accessed_at": "2026-10-04", "allowed_use": "仅支持祭神祀祖的基础礼俗义。",
        "notes": "不支持职衔、职官制度、族属、人祭制度或作者直接取源。",
    },
]

RESIDUAL_CLAIMS: list[dict[str, str]] = [
    {
        "claim_id": "ZHOR-020252", "item_id": "NOM-000698", "claim_type": "established-sense", "lineage": "uncertain",
        "claim_text": "辞书所列月光、月晕时周围彩色云气义可作名称背景；本书所指仍为望月体内的剧毒材料，不将两层混同。",
        "source_id": "SRC-M2-LAST24-001",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=164562&la=1&powerMode=0",
        "evidence_excerpt_or_fact": "《月华》条列月光义及月晕时四周彩色云气义；这些普通辞义不解释小说材料的毒性、形态或来源。",
        "accessed_at": "2026-10-04", "evidence_receipt_id": "", "status": "supported",
        "notes": "书外只采普通义。小说材料依古神涂司记忆传承所述；可能的阅读反差不等于作者有意反讽，不推月神、发光、解毒机制或古源。",
    },
    {
        "claim_id": "ZHOR-020253", "item_id": "NOM-001109", "claim_type": "allusion", "lineage": "uncertain",
        "claim_text": "馆藏目录记录梁羽生《七剑下天山》及所查1997版；与本书五字标题比较只支持可能题名回声。",
        "source_id": "SRC-M2-LAST24-002",
        "locator": "https://library.toread.bocach.gov.tw/webpac_rwd/content.cfm?mid=198287",
        "evidence_excerpt_or_fact": "该馆藏目录的题名字段为《七剑下天山》，责任者梁羽生，记录所示版本为1997年版；本书题头为《七剑斩天山（一）》，首二字、末二字相同而动词有别。",
        "accessed_at": "2026-10-04", "evidence_receipt_id": "", "status": "supported",
        "notes": "1997仅为所查版本年；不声称初版、直接借用、确定互文、情节相似或作者意图。文化外证不批准术名身份；当前poetic-compound类别沿独立other-kind-form A/C。",
    },
    {
        "claim_id": "ZHOR-020254", "item_id": "NOM-003336", "claim_type": "established-sense", "lineage": "uncertain",
        "claim_text": "辞书所载祭神祀祖基础义仅提供本处最低礼俗背景；凡人持职者的称谓及职责来自锁定的书内判断。",
        "source_id": "SRC-M2-LAST24-003",
        "locator": "https://dict.revised.moe.edu.tw/dictView.jsp?ID=88912&la=0&powerMode=0",
        "evidence_excerpt_or_fact": "教育部《重編國語辭典修訂本》“祭祀”条释为祭神祀祖的泛称。",
        "accessed_at": "2026-10-04", "evidence_receipt_id": "", "status": "supported",
        "notes": "词典只支持基础义；不将其写成职官制度来源或“礼官”职业义。凡人持职者服务蝎庙，绿魔蝎为服务对象而非其已证族属；“代代”仅职分连续，不证血缘世袭；献王林肉身，非老者自献。",
    },
]

ADJUDICATION_MEMBER_EXCERPTS = {
    "NOM-000698": "698 月华：辞书月光／月晕时彩云义可作名称背景",
    "NOM-001109": "1109 七剑斩天山：图书馆书目只证梁羽生《七剑下天山》题名及所查1997版",
}


def fail(message: str) -> None:
    raise SystemExit(message)


def file_hash(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest().upper()


def ref(path: str, digest: str) -> dict[str, str]:
    actual = file_hash(path)
    if actual != digest:
        fail(f"lock drift: {path}: expected {digest}, got {actual}")
    return {"path": path, "sha256": digest}


def artifact_ref(key: str) -> dict[str, str]:
    path, digest = ARTIFACTS[key]
    return ref(path, digest)


def read_tsv(path: str, header: tuple[str, ...]) -> list[dict[str, str]]:
    with (ROOT / path).open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if tuple(reader.fieldnames or ()) != header:
            fail(f"TSV header drift: {path}")
        rows = list(reader)
    if any(None in row for row in rows):
        fail(f"malformed TSV row: {path}")
    return rows


def write_tsv(path: Path, header: tuple[str, ...], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=header, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def load_context_anchors() -> dict[str, str]:
    anchors: dict[str, str] = {}
    with (ROOT / "build/manifests/paragraphs.jsonl").open("r", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            anchors[row["paragraph_id"]] = row["zh_critical"]
    with (ROOT / "build/manifests/source-units.jsonl").open("r", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            anchors[f'{row["source_unit_id"]}#heading'] = row["heading_critical"]
    return anchors


def load_runtime_witnesses() -> dict[str, dict[str, Any]]:
    data = json.loads((ROOT / f"{RUNTIME}/runtime-witnesses.json").read_text(encoding="utf-8"))
    return {row["name"]: row for row in data}


def profile_refs(profile: str, runtime_witnesses: dict[str, dict[str, Any]]) -> list[dict[str, str]]:
    spec = CHAIN_SPECS[profile]
    refs = [artifact_ref(spec[key]) for key in ("producer_artifact", "counter_artifact", "adjudicator_artifact")]
    runtime_key = spec.get("runtime_key")
    if runtime_key:
        runtime = runtime_witnesses[runtime_key]
        if runtime["task_id"] != spec["adjudicator_task"]:
            fail(f"runtime task identity mismatch for {profile}")
        if runtime["artifact"] != artifact_ref(spec["adjudicator_artifact"]):
            fail(f"runtime adjudication artifact mismatch for {profile}")
        refs.extend(runtime["runtime_evidence"][key] for key in ("request", "stdout", "result", "artifact"))
    return refs


def unique_refs(refs: list[dict[str, str]]) -> list[dict[str, str]]:
    seen: set[tuple[str, str]] = set()
    out: list[dict[str, str]] = []
    for entry in refs:
        key = (entry["path"], entry["sha256"])
        if key not in seen:
            seen.add(key)
            out.append(entry)
    return out


def load_source_rows() -> tuple[list[dict[str, str]], dict[str, dict[str, str]]]:
    header = p.RESEARCH_SOURCE_HEADER
    current_rows = read_tsv("data/research/sources.tsv", header)
    existing: dict[str, dict[str, str]] = {}
    for row in current_rows:
        if row["source_id"] in existing:
            fail(f"duplicate existing source id: {row['source_id']}")
        existing[row["source_id"]] = row
    projected: list[dict[str, str]] = []
    for path in (f"{SOCIAL}/sources.tsv", f"{EIGHTEEN}/sources.tsv"):
        projected.extend(read_tsv(path, header))
    for row in RESIDUAL_SOURCES:
        if set(row) != set(header):
            fail(f"residual source schema mismatch: {row['source_id']}")
        projected.append(dict(row))
    merged = dict(existing)
    new_rows: dict[str, dict[str, str]] = {}
    for row in projected:
        source_id = row["source_id"]
        old = merged.get(source_id)
        if old is not None:
            if old != row:
                fail(f"source metadata collision differs from locked registry: {source_id}")
            continue
        merged[source_id] = row
        new_rows[source_id] = row
    return [new_rows[key] for key in sorted(new_rows)], merged


def load_claim_rows() -> list[dict[str, str]]:
    header = p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"]
    rows: list[dict[str, str]] = []
    for path in (f"{SOCIAL}/chinese-origins.tsv", f"{EIGHTEEN}/chinese-origins.tsv"):
        rows.extend(read_tsv(path, header))
    rows.extend(dict(row) for row in RESIDUAL_CLAIMS)
    for row in rows:
        # The locked adjudications adopt these claims; no receipt is fabricated.
        row["status"] = "supported"
        row["evidence_receipt_id"] = ""
    return rows


def scope_lines(profile: str, item: dict[str, Any], item_row: dict[str, str]) -> tuple[int, int]:
    selector = item["scope"]
    c_ref = artifact_ref(CHAIN_SPECS[profile]["counter_artifact"])
    lines = (ROOT / c_ref["path"]).read_text(encoding="utf-8").splitlines(keepends=True)
    if selector.startswith("social-"):
        marker = {
            "social-false": "### SSI-N1-FALSEDRAGON：",
            "social-near": "### SSI-N1-NEARMOON：",
            "social-rice": "### SSI-N1-RICE：",
        }[selector]
        matches = [i for i, line in enumerate(lines) if line.startswith(marker)]
        if len(matches) != 1:
            fail(f"{item_row['item_id']}: expected one locked social section marker")
        start = matches[0]
        end = next((i for i in range(start + 1, len(lines)) if re.match(r"^#{1,6}\s", lines[i])), len(lines))
    elif selector == "seven-row":
        form = item_row["zh_form"]
        matches = [i for i, line in enumerate(lines) if line.lstrip().startswith("|") and f"| {form} |" in line]
        if len(matches) != 1:
            fail(f"{item_row['item_id']}: expected one exact seven-item C table row")
        start, end = matches[0], matches[0] + 1
    elif selector in {"eleven-section", "five-section"}:
        ordinal = item["ordinal"]
        marker = (
            f"### {ordinal}．{item_row['zh_form']}"
            if selector == "eleven-section"
            else f"### {ordinal}．{item_row['item_id']} {item_row['zh_form']}"
        )
        matches = [i for i, line in enumerate(lines) if line.startswith(marker)]
        if len(matches) != 1:
            fail(f"{item_row['item_id']}: expected one locked member heading {marker!r}")
        start = matches[0]
        end = next((i for i in range(start + 1, len(lines)) if re.match(r"^#{1,6}\s", lines[i])), len(lines))
    elif selector == "whole-jisi":
        start, end = 0, len(lines)
    else:
        fail(f"unknown scope selector: {selector}")
    if start >= end:
        fail(f"empty reviewed scope for {item_row['item_id']}")
    return start + 1, end


def member_adjudication_excerpt(profile: str, item: dict[str, Any], item_row: dict[str, str]) -> str:
    if item_row["item_id"] in ADJUDICATION_MEMBER_EXCERPTS:
        excerpt = ADJUDICATION_MEMBER_EXCERPTS[item_row["item_id"]]
    elif profile == "jisi":
        excerpt = JISI_A_EXCERPT
    else:
        spec = CHAIN_SPECS[profile]
        a_ref = artifact_ref(spec["adjudicator_artifact"])
        text = (ROOT / a_ref["path"]).read_text(encoding="utf-8")
        marker = item["member_key"] if profile == "social" else item_row["zh_form"]
        candidates = []
        for line in text.splitlines():
            if marker not in line:
                continue
            if profile == "social" and "accepted" not in line:
                continue
            if profile == "seven" and not (line.startswith("**") and ("采用" in line or "限改" in line)):
                continue
            if profile == "eleven" and not (line.startswith(f"### {item['ordinal']}．") and ("采用" in line or "限改" in line)):
                continue
            candidates.append(line.strip().strip("*").strip())
        if len(candidates) != 1:
            fail(f"{item_row['item_id']}: cannot identify one exact A member disposition")
        excerpt = candidates[0]
    a_ref = artifact_ref(CHAIN_SPECS[profile]["adjudicator_artifact"])
    if excerpt not in (ROOT / a_ref["path"]).read_text(encoding="utf-8"):
        fail(f"{item_row['item_id']}: adjudication excerpt is not in locked A")
    return excerpt


def claim_local_anchors(rows: list[dict[str, str]], current_anchor: str, extra: list[str], contexts: dict[str, str]) -> list[dict[str, str]]:
    found = {current_anchor, *extra}
    pattern = re.compile(r"SU-[0-9]{6}(?:-P[0-9]{4}|#heading)")
    for row in rows:
        for field in ("locator", "evidence_excerpt_or_fact"):
            for anchor in pattern.findall(row[field]):
                if anchor in contexts:
                    found.add(anchor)
    unknown = sorted(anchor for anchor in found if anchor not in contexts)
    if unknown:
        fail(f"local anchor(s) absent from current manifests: {unknown}")
    return [{"anchor": anchor, "sha256": p.sha256_text(contexts[anchor])} for anchor in sorted(found)]


def chain_evidence(profile: str, runtime_witnesses: dict[str, dict[str, Any]], extras: list[str] | None = None) -> list[dict[str, str]]:
    refs = profile_refs(profile, runtime_witnesses)
    refs.extend(artifact_ref(key) for key in (extras or []))
    return unique_refs(refs)


def make_chain(profile: str, member: dict[str, Any], runtime_witnesses: dict[str, dict[str, Any]]) -> dict[str, Any]:
    spec = CHAIN_SPECS[profile]
    producer_ref = artifact_ref(spec["producer_artifact"])
    counter_ref = artifact_ref(spec["counter_artifact"])
    adjudicator_ref = artifact_ref(spec["adjudicator_artifact"])
    adjudication: dict[str, Any] = {
        "task_id": spec["adjudicator_task"], "artifact": adjudicator_ref,
        "locks_counter_review_sha256": counter_ref["sha256"],
        "disposition": "adopted-with-limits", "disposition_excerpt": spec["disposition_excerpt"],
    }
    if "runtime_key" in spec:
        adjudication["runtime_evidence"] = runtime_witnesses[spec["runtime_key"]]["runtime_evidence"]
    return {
        "schema_version": 2,
        "producer": {"task_id": spec["producer_task"], "artifact": producer_ref},
        "counter_review": {"task_id": spec["counter_task"], "artifact": counter_ref, "locks_producer_sha256": producer_ref["sha256"]},
        "adjudication": adjudication,
        "members": [member],
        "attachments": [],
    }


def residual_interpretation(item_id: str) -> tuple[str, str]:
    if item_id == "NOM-000698":
        return (
            "月华在首锚是古神涂司记忆传承所述望月体内的剧毒材料；普通辞书义只作为名称背景。",
            "不由月光义重释毒物为照明；不推毒性机制、形态、来源、月神、发光、作者有意反讽或古源。可能反差不是作者意图事实。",
        )
    if item_id == "NOM-001109":
        return (
            "源单元标题“七剑斩天山（一）”在五字题名层面与《七剑下天山》形成可能的现代题名回声；现行条目类别按独立身份裁定保留为poetic-compound。",
            "图书目录只证明所查版本书目；1997不是初版年。不推直接借用、确定互文、情节相似、固定术名、小说角色说出该题名或作者意图。",
        )
    if item_id == "NOM-003336":
        return (
            "“祭祀”在服务绿魔蝎复活的蝎庙语境中，是凡人持职者的职衔／称谓；首锚为当面呼称，后文由老者自陈代代任职，献王林肉身供夺舍。",
            "书外仅采辞书祭神祀祖基础义，不据辞书认定职官制度或职业史。持职者族属未定，绿魔蝎是服务对象；“代代”仅职分连续、不证血缘世袭；献祭的是王林肉身，不是老者自献。NOM-000511礼仪行为不与本项职衔合并。",
        )
    fail(f"no residual interpretation for {item_id}")


def build() -> dict[str, Any]:
    for path, digest in LOCKS.items():
        ref(path, digest)
    for path in ARTIFACTS:
        artifact_ref(path)

    current_items = read_tsv(f"{CANDIDATE}/items.tsv", p.NOMENCLATURE_TABLE_SCHEMAS["items"])
    item_owners = {row["item_id"]: row for row in current_items}
    if len(item_owners) != len(current_items):
        fail("duplicate current item_id")
    candidate_origins = read_tsv(f"{CANDIDATE}/chinese-origins.tsv", p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"])
    candidate_names = read_tsv(f"{CANDIDATE}/name-analysis.tsv", p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"])

    projected_items: dict[str, dict[str, str]] = {}
    for path in (f"{SOCIAL}/items.tsv", f"{EIGHTEEN}/items.tsv"):
        for row in read_tsv(path, p.NOMENCLATURE_TABLE_SCHEMAS["items"]):
            if row["item_id"] in projected_items:
                fail(f"duplicate projected item: {row['item_id']}")
            projected_items[row["item_id"]] = row
    expected_additions = {f"NOM-{number:06d}" for number in range(3338, 3359)}
    if set(projected_items) != expected_additions:
        fail("the two locked projections no longer identify exactly NOM-003338..NOM-003358")
    for item_id, proposed in projected_items.items():
        live = item_owners.get(item_id)
        if live is None or any(live[key] != proposed[key] for key in ("zh_form", "kind", "first_source_unit", "context_anchor")):
            fail(f"current item identity/anchor differs from adjudicated projection: {item_id}")

    candidate_claim_ids = {row["claim_id"] for row in candidate_origins}
    origins = load_claim_rows()
    if len({row["claim_id"] for row in origins}) != len(origins):
        fail("duplicate generated claim id")
    if candidate_claim_ids & {row["claim_id"] for row in origins}:
        fail("generated claim ID collides with current candidate")
    if len(origins) != 56:
        fail(f"expected 56 complete projected/residual claim rows, got {len(origins)}")
    added_sources, combined_sources = load_source_rows()
    if len(added_sources) != 13:
        fail(f"expected 13 genuinely new source rows, got {len(added_sources)}")

    origins_by_item: dict[str, list[dict[str, str]]] = {}
    for row in origins:
        origins_by_item.setdefault(row["item_id"], []).append(row)
    contexts = load_context_anchors()
    runtime_witnesses = load_runtime_witnesses()
    receipt_report = p.validate_task_receipts()
    if not receipt_report["valid"]:
        fail("official task receipts do not validate: " + "; ".join(receipt_report["errors"][:5]))
    census = p.m2_external_input_census(item_owners)
    actual_additions = {
        value["item_id"] for value in census.values()
        if value.get("variants") and all(row["source"] == "actual-addition" for row in value["variants"])
    }

    extra_evidence = {
        "NOM-001109": ["other_kind_p", "other_kind_c", "other_kind_a"],
        "NOM-003336": ["terminal_a"],
    }
    groups: list[dict[str, Any]] = []
    local_validations = 0
    for index, item in enumerate(ITEM_SPECS, 1):
        item_id = item["item_id"]
        item_row = item_owners.get(item_id)
        if item_row is None:
            fail(f"current candidate lacks declared input: {item_id}")
        profile = item["chain"]
        rows = origins_by_item.get(item_id, [])
        external_rows = sorted((row for row in rows if row["claim_type"] != "novel-sense"), key=lambda row: row["claim_id"])
        is_no_external = not external_rows
        if item_id == "NOM-003358" and not is_no_external:
            fail("青霖之血 A/C bounded no-extra disposition unexpectedly has an external claim")
        if item_id != "NOM-003358" and is_no_external:
            fail(f"positive input lacks external claim rows: {item_id}")

        member_excerpt = member_adjudication_excerpt(profile, item, item_row)
        evidence = chain_evidence(profile, runtime_witnesses, extra_evidence.get(item_id))
        if item_id in {"NOM-000698", "NOM-001109"}:
            evidence = unique_refs(evidence + [artifact_ref("retirement_c"), artifact_ref("retirement_a")])

        anchors = claim_local_anchors(
            rows, item_row["context_anchor"],
            ["SU-001889-P0007", "SU-001889-P0017"] if item_id == "NOM-003336" else [],
            contexts,
        )
        if item_id in {"NOM-000698", "NOM-001109", "NOM-003336"}:
            interpretation, extra_limits = residual_interpretation(item_id)
        else:
            local = next((row for row in rows if row["claim_type"] == "novel-sense"), None)
            interpretation = (
                local["claim_text"] + " " + local["evidence_excerpt_or_fact"]
                if local else item_row["notes"]
            )
            extra_limits = ""
        limit_parts = [extra_limits] if extra_limits else []
        if item_row["notes"] and item_id != "NOM-003336":
            limit_parts.append("当前候选条目注释及本地限制：" + item_row["notes"])
        claim_notes = [row["notes"] for row in rows if row["notes"]]
        if claim_notes:
            limit_parts.append("锁定投影claim边界：" + "；".join(claim_notes))
        limit_parts.append(CHAIN_SPECS[profile]["chain_rationale"])
        limits = " ".join(limit_parts)
        later_guidance = (
            "本组仍为中文M2研究载荷；只有M1与M2分别通过后才进入N2–N4。"
            "后续措辞须保留本组声源、条件、可能性及未证来源边界，不预设英语候选。"
        )
        rationale = (
            f"逐项消费锁定P/C/A。A项摘录：“{member_excerpt}”。"
            f"{'此组不追加外源仅限A/C已经裁明的本地任务对象断言。' if is_no_external else '仅将A已采用且有界的外部结论装入v2 claim与来源映射。'}"
            "本机械装配不产生新文学判断或正式接受。"
        )
        if item_id == "NOM-001109":
            rationale += "当前poetic-compound身份另由独立other-kind-form P/C/A裁定；文化回声本身不批准类别。"
        if item_id == "NOM-003336":
            rationale += "新祭祀窄A/C覆盖残余映射旧措辞；正式items旧notes需根任务按手递单独处理，本片段不回写。"

        group: dict[str, Any] = {
            "group_id": f"M2-SCREEN-LAST24-{index:04d}",
            "input_ids": [f"item:{item_id}"],
            "mode": "no-additional-external" if is_no_external else "reuse",
            "item_ids": [item_id],
            "required_claim_ids": [row["claim_id"] for row in external_rows],
            "rationale": rationale,
            "in_book_interpretation": interpretation,
            "limits": limits,
            "evidence": evidence,
            "local_anchors": anchors,
            "destination": None,
            "later_translation_guidance": later_guidance,
        }
        if item.get("identity_change"):
            group["identity_change"] = True

        if not is_no_external:
            start_line, end_line = scope_lines(profile, item, item_row)
            c_ref = artifact_ref(CHAIN_SPECS[profile]["counter_artifact"])
            c_lines = (ROOT / c_ref["path"]).read_text(encoding="utf-8").splitlines(keepends=True)
            selected = "".join(c_lines[start_line - 1:end_line])
            reviewed_scope: dict[str, Any] = {
                "artifact": c_ref, "start_line": start_line, "end_line": end_line,
                "sha256": p.sha256_text(selected),
            }
            if item_id in expected_additions:
                reviewed_scope["original_member_token"] = item_row["zh_form"]
            required = group["required_claim_ids"]
            member = {
                "item_id": item_id,
                "claim_ids": required,
                "source_ids": sorted({row["source_id"] for row in external_rows}),
                "name_analysis_ids": sorted(
                    row["name_analysis_id"] for row in candidate_names
                    if row["item_id"] == item_id and row["status"] in {"reviewed", "approved"}
                ),
                "local_anchors": anchors,
                "adjudication_excerpt": member_excerpt,
                "projection_sha256": "",
                "input_ids": group["input_ids"],
                "external_claims": [],
                "reviewed_scope": reviewed_scope,
            }
            group["inherited_chain"] = make_chain(profile, member, runtime_witnesses)
            member["projection_sha256"] = p.canonical_payload_sha256(
                p._m2_external_inherited_member_projection(
                    group, member,
                    tables={"chinese-origins": origins, "name-analysis": candidate_names},
                    source_metadata=combined_sources,
                )
            )
            group["inherited_chain"]["members"] = [member]
            _, errors = p._validate_m2_external_inherited_chain(
                group,
                item_owners=item_owners,
                tables={"chinese-origins": origins, "name-analysis": candidate_names},
                source_metadata=combined_sources,
                evidence_refs={(row["path"], row["sha256"]) for row in group["evidence"]},
                group_anchors={row["anchor"]: row["sha256"] for row in anchors},
                receipts=receipt_report,
                actual_addition_ids=actual_additions,
            )
            if errors:
                fail("local inherited-chain validation failed for " + group["group_id"] + ":\n  - " + "\n  - ".join(errors))
            local_validations += 1
        groups.append(group)

    if len(groups) != 24 or local_validations != 23:
        fail(f"expected 24 groups/23 local positive-chain validations, got {len(groups)}/{local_validations}")
    if sum(len(group["required_claim_ids"]) for group in groups) != 35:
        fail("expected 35 externally required claims across this partial batch")

    if not expected_additions <= actual_additions:
        fail("one or more declared objects is not an actual addition in the current census")
    wanted_inputs = {f"item:{item['item_id']}" for item in ITEM_SPECS}
    if not wanted_inputs <= set(census):
        fail("one or more declared inputs is outside the current M2 census")

    payload = {
        "schema_version": 2,
        "source_critical_sha256": LOCKS["build/zh-critical.txt"],
        "input_locks": list(p.M2_EXTERNAL_INPUT_LOCKS),
        "tp_source_migration": {
            "from_critical_sha256": p.M2_EXTERNAL_TP_CRITICAL,
            "to_critical_sha256": LOCKS["build/zh-critical.txt"],
            "rationale": "沿construction现行AF047至D758迁移；本片段只绑定当前D758锚，不重做TP准备。",
            "evidence": [ref("build/zh-critical.txt", LOCKS["build/zh-critical.txt"])],
        },
        "prior_snapshot": None,
        "dispositions": groups,
        "notes": (
            "本文件是仅含21项真实新增及残余3项正向输入的24输入片段。它不代表3765项全池已去向、不构成PROJECT完整审查或正式M2接受。"
            "已裁投影的53行claim及对应来源不丢弃；状态映射为supported表示其既有P/C/A结论可供受控装配消费，不是本job新增研究或签发收据。"
            "青霖之血仅沿A/C限定的无需新增外源断言；祭祀使用新窄A/C，不复制旧ZHOR-005367合写结论。"
        ),
    }
    if any(row["source_id"] not in combined_sources for row in origins):
        missing = sorted({row["source_id"] for row in origins if row["source_id"] not in combined_sources})
        fail("claim source metadata missing: " + ", ".join(missing))
    return {
        "payload": payload, "claims": origins, "sources": added_sources,
        "combined_sources": combined_sources,
        "candidate_names": candidate_names,
        "item_owners": item_owners,
        "contexts": contexts,
        "receipts": receipt_report,
        "scoped_census": {key: census[key] for key in sorted(wanted_inputs)},
        "counts": {
            "inputs": len(groups), "actual_additions": len(expected_additions),
            "residual_positive": 3, "groups_with_chain": local_validations,
            "required_external_claims": sum(len(group["required_claim_ids"]) for group in groups),
            "claim_rows": len(origins), "new_source_rows": len(added_sources),
        },
    }


def validate_24_input_fragment(result: dict[str, Any]) -> dict[str, Any]:
    """Run the standard screen validator against only these exact 24 census rows."""
    with tempfile.TemporaryDirectory(prefix=".last24-validation-", dir=JOB) as temp_name:
        temp = Path(temp_name)
        fragment_path = temp / "input-dispositions.fragment.json"
        fragment_path.write_text(json.dumps(result["payload"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        source_path = temp / "combined-sources.tsv"
        write_tsv(source_path, p.RESEARCH_SOURCE_HEADER, [result["combined_sources"][key] for key in sorted(result["combined_sources"])])
        fragment_ref = {
            "path": fragment_path.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(fragment_path.read_bytes()).hexdigest().upper(),
        }
        manifest = {
            "source_critical_sha256": result["payload"]["source_critical_sha256"],
            "screening_evidence": fragment_ref,
        }
        original_census = p.m2_external_input_census
        scoped_item_ids = {key.removeprefix("item:") for key in result["scoped_census"]}
        scoped_owners = {item_id: result["item_owners"][item_id] for item_id in scoped_item_ids}
        try:
            p.m2_external_input_census = lambda _owners: result["scoped_census"]
            report = p.validate_m2_external_screening(
                manifest,
                result["payload"]["source_critical_sha256"],
                item_owners=scoped_owners,
                tables={
                    "chinese-origins": result["claims"],
                    "name-analysis": result["candidate_names"],
                },
                context_anchors=result["contexts"],
                research_sources_path=source_path,
                receipts=result["receipts"],
            )
        finally:
            p.m2_external_input_census = original_census
        expected_items = scoped_item_ids
        if (
            not report["valid"]
            or not report["complete"]
            or report["disposed_inputs"] != 24
            or set(report["covered_item_ids"]) != expected_items
            or report["screening_sha256"] != fragment_ref["sha256"]
        ):
            fail("standard 24-input scoped screening validation failed: " + "; ".join(report["errors"][:12]))
        return {
            "scope": "exact 24 declared inputs only; not the 3765-input PROJECT pool",
            "valid": report["valid"],
            "complete_within_scope": report["complete"],
            "input_total": report["input_total"],
            "disposed_inputs": report["disposed_inputs"],
            "covered_item_count": len(report["covered_item_ids"]),
            "inherited_chain_count": len(report["inherited_group_ids"]),
            "errors": report["errors"],
        }


def main() -> None:
    result = build()
    scoped_report = validate_24_input_fragment(result)
    out = JOB / "payload"
    out.mkdir(parents=True, exist_ok=True)
    write_tsv(out / "chinese-origins.tsv", p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"], result["claims"])
    write_tsv(out / "sources.tsv", p.RESEARCH_SOURCE_HEADER, result["sources"])
    (out / "input-dispositions.fragment.json").write_text(
        json.dumps(result["payload"], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8", newline="\n",
    )
    print(json.dumps({"status": "local-fragment-valid", **result["counts"], "screening_scope_validation": scoped_report}, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
