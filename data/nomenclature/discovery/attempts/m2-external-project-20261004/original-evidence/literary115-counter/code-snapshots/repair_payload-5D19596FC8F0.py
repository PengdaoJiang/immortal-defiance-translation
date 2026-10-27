"""Reproduce this C's bounded L115 replacement; never edit producer or root data.

Run with python -B repair_payload.py. --check rebuilds in memory and compares
delivered bytes; it does not overwrite frozen outputs. No network or subprocess.
"""
from __future__ import annotations

import copy
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
P = ROOT / "build/cli-construction/resume-m2-dawn-and-literary115-20261004-g/job-02"
MAP = "data/nomenclature/discovery/r1-20261004-literary-tp115.attachment-map.json"
ITEMS = "build/staging/m2-external-20261004-current-candidate/nomenclature/items.tsv"
FORMS = "build/staging/m2-external-20261004-current-candidate/nomenclature/forms.tsv"
OLD_NAMES = "build/staging/m2-external-20261004-current-candidate/nomenclature/name-analysis.tsv"
CRITICAL = "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00"
ME = "01a10527-ec07-7cf1-8863-206477aea36a"
PRODUCER = "01a104d3-2dd0-70d2-9b83-c1cda579953c"
LOCKS = {
    (P / "build_payload.py"): "B746DE59AA317F13FA8293A3BAE720370396D39D0E74B09F54CC1C8BB0EE5BDA",
    (P / "verify_payload.py"): "71043929B5F328E0FE5034CF9AD9B7A58D0DFF2FCE55305EA78F1040EFFC1015",
    (P / "payload/chinese-origins.tsv"): "862A1F30EEECE3962115EE5EF77F254114D2F274A80BB17F75CA434345FF6365",
    (P / "payload/sources.tsv"): "FAC4A00E86E625CBFDADA46989E638D72D7B3AE89992590F8CE52D0C3416C106",
    (P / "payload/input-dispositions.fragment.json"): "1A7F175E5DDA2E49A5FC596A47D37C814FB60245F2407011C9822530DC209C5F",
    (ROOT / MAP): "34CB53AB990F9FF7D825F2B79561C8A7114185CC880B62FAB195F44E39FB8536",
    (ROOT / "scripts/novel_pipeline.py"): "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294",
    (ROOT / ITEMS): "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF",
    (ROOT / FORMS): "4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04",
    (ROOT / OLD_NAMES): "FAA46258EA412F82A0651BF4C9D2702541B547ED0E4CD95E88F7E557E9623A8C",
    (ROOT / "build/zh-critical.txt"): CRITICAL,
    (ROOT / "build/manifests/paragraphs.jsonl"): "86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB",
}
TAIL_MARKER = "原A完整锁稿随本组附入；其中未明确指向本ID的其他成员事实不移作本项事实：\n"
EIGHT = {"claim_type", "lineage", "claim_text", "source_id", "locator", "evidence_excerpt_or_fact", "accessed_at", "notes"}


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def json_bytes(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def tsv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def tsv_bytes(rows, header):
    out = io.StringIO(newline="")
    w = csv.DictWriter(out, fieldnames=header, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode("utf-8")


def sid(number):
    return f"SRC-M2-L115-{number:03d}"


def source_key(claim):
    return claim["notes"].split("来源键：", 1)[1].split("；", 1)[0]


def first_thread(job):
    with (job / "stdout.jsonl").open(encoding="utf-8-sig") as f:
        event = json.loads(next(f))
    assert event["type"] == "thread.started"
    return event["thread_id"]


def field_diff(before, after, path=""):
    """Exact field differences without duplicating unchanged copied A tails."""
    out = []
    if before == after:
        return out
    if isinstance(before, dict) and isinstance(after, dict):
        for key in sorted(before.keys() | after.keys()):
            if key not in before or key not in after:
                out.append({"path": path + "/" + key, "before": before.get(key), "after": after.get(key)})
            else:
                out.extend(field_diff(before[key], after[key], path + "/" + key))
    elif isinstance(before, str) and isinstance(after, str) and max(len(before), len(after)) > 800:
        prefix = 0
        while prefix < min(len(before), len(after)) and before[prefix] == after[prefix]:
            prefix += 1
        suffix = 0
        while suffix < min(len(before), len(after)) - prefix and before[-suffix-1] == after[-suffix-1]:
            suffix += 1
        out.append({"path": path, "before_sha256": sha(before.encode()), "after_sha256": sha(after.encode()),
                    "common_prefix_characters": prefix, "common_suffix_characters": suffix,
                    "before_changed_span": before[prefix:len(before)-suffix if suffix else len(before)],
                    "after_changed_span": after[prefix:len(after)-suffix if suffix else len(after)]})
    elif isinstance(before, list) and isinstance(after, list) and len(before) == len(after):
        for i, (b, a) in enumerate(zip(before, after)):
            out.extend(field_diff(b, a, path + "/" + str(i)))
    else:
        out.append({"path": path, "before": before, "after": after})
    return out


def build():
    assert first_thread(HERE) == ME and first_thread(P) == PRODUCER
    request = read_json(P / "request.json")
    assert request["task_id"] == PRODUCER and request["status"] == "failed"
    assert "5400" in request["error"] and not (P / "handoff.md").exists()
    for path, expected in LOCKS.items():
        assert sha(path.read_bytes()) == expected, str(path)
    amap = read_json(ROOT / MAP)
    for batch in amap["locks"]["batches"].values():
        for key in ("producer_lock_as_cited_in_C_A_not_reread", "counter_review", "adjudication"):
            ref = batch[key]
            assert sha((ROOT / ref["file"]).read_bytes()) == ref["sha256"]
    old_doc = read_json(P / "payload/input-dispositions.fragment.json")
    old_claims = tsv(P / "payload/chinese-origins.tsv")
    old_sources = tsv(P / "payload/sources.tsv")
    assert len(old_doc["dispositions"]) == 115 and len(old_claims) == 36 and len(old_sources) == 110
    assert max(int(s["source_id"].rsplit("-", 1)[1]) for s in old_sources) == 110
    assert Counter(g["mode"] for g in old_doc["dispositions"]) == {"reuse": 83, "no-additional-external": 32}
    doc = copy.deepcopy(old_doc)
    groups = {g["input_ids"][0].removeprefix("item:"): g for g in doc["dispositions"]}
    maps = {row["id"]: row for row in amap["inputs"]}
    claims = copy.deepcopy(old_claims)
    sources = {s["source_id"]: copy.deepcopy(s) for s in old_sources}
    retired_claims = {
        "ZHOR-018262": "凤毛麟角串到杏花村的第二条；18261改接37699后本行为错误多余分叉，不复用编号。",
        "ZHOR-018270": "王湾诗的导航入口不另立内容正证；采用18269绑定的1982016固定版，入口留旧锁。",
        "ZHOR-018274": "HY1733本链仅核卷题和目录，不能独立承担山水三段正文；保QLZ1602正文和指月录固定版。",
    }
    claims = [c for c in claims if c["claim_id"] not in retired_claims]
    cb = {c["claim_id"]: c for c in claims}

    # Actual reviewed URLs, including balanced parentheses; no network discovery.
    for number, url in {
        15: "https://zh.wikisource.org/wiki/俠客行_(李白)",
        18: "https://zh.wikisource.org/wiki/將進酒_(李白)",
        37: "https://zh.wikisource.org/zh-hans/渡漢江_(宋之問)",
        91: "https://zh.wikisource.org/wiki/水滸傳_(70回本)/第70回",
    }.items():
        assert url in sources[sid(number)]["allowed_use"]
        sources[sid(number)]["locator"] = url

    titles = {
        3: "《摩诃僧祇律》卷七（CBETA 2023.Q4电子书，台大托管）",
        6: "教育部《重编国语辞典修订本》醍醐灌顶（51965）",
        9: "《“星星之火，可以燎原”》（共产党员网转载）",
        13: "教育部《重编国语辞典修订本》栋梁之材（49042）",
        30: "道教文化资料库：雷法",
        31: "教育部《重编国语辞典修订本》包罗（15449）",
        32: "教育部《重编国语辞典修订本》庇佑（17784）",
        33: "《庄子·德充符》固定版11117688",
        57: "《十住毘婆沙论》卷十七（CBETA T26n1521 XML）",
        76: "中文页4683（阴阳释文；沿锁C定位）",
        80: "教育部《重编国语辞典修订本》四星（143683）",
        83: "教育部《重编国语辞典修订本》祭祀（88912）",
        96: "教育部《重编国语辞典修订本》惊弓之鸟（95990）",
    }
    for number, title in titles.items():
        sources[sid(number)]["title"] = title
    for s in sources.values():
        host = urlsplit(s["locator"]).hostname
        if host == "zh.wikisource.org":
            s["publisher_or_owner"] = "维基文库（中文电子转录；不冒充已校刊本）"
        elif host == "ctext.org":
            s["publisher_or_owner"] = "中国哲学书电子化计划（中文电子转录）"
    for number in (30, 51):
        sources[sid(number)]["authority_level"] = "institutional"
    # F2 and 祭祀 share a printed row, but only the latter has the 08-28 date.
    sources[sid(76)]["accessed_at"] = "2026-10-04"

    lit_rows = amap["source_registry"]["lit"]["verbatim_source_records"]
    soul_rows = amap["source_registry"]["soul"]["verbatim_source_records"]
    phoenix_qualification = next(x for x in lit_rows if "[凤毛麟角37699]" in x)
    demon_qualification = next(x for x in soul_rows if x.startswith("E01魔头"))
    h2ref = next(x for x in amap["source_registry"]["lit"]["inherited_chain_refs"] if x["key"] == "H2")
    h2text = (ROOT / h2ref["file"]).read_text(encoding="utf-8")
    assert sha(h2text.encode("utf-8")) == h2ref["sha256"]
    h2line = next(x for x in h2text.splitlines() if x.startswith('- [S11“无情”]'))

    def add_source(number, title, url, date, qualification):
        assert sid(number) not in sources and number > 110
        sources[sid(number)] = {
            "source_id": sid(number), "tier": "authoritative-reference", "language": "zh",
            "source_kind": "dictionary", "authority_level": "institutional", "title": title,
            "publisher_or_owner": "台湾教育部《重编国语辞典修订本》", "locator": url,
            "accessed_at": date, "allowed_use": qualification,
            "notes": "沿已锁中文审裁证据补齐确切来源登记；本包装C未外查。",
        }

    add_source(111, "教育部凤毛麟角（37699）", "https://dict.revised.moe.edu.tw/dictView.jsp?ID=37699&la=0&powerMode=0", "2026-10-04", phoenix_qualification + "\n本登记仅指37699的稀罕珍贵义；同表另两词各归其条目。")
    add_source(112, "教育部魔头（27418）", "https://dict.revised.moe.edu.tw/dictView.jsp?ID=27418&la=0&powerMode=0", "2026-08-28", demon_qualification)
    add_source(113, "教育部无情（159140）", "https://dict.revised.moe.edu.tw/dictView.jsp?ID=159140&la=0&powerMode=0", "2026-10-04", h2line + "\n本源仅无情四项分义；继承H2之A实读，TP001由本批C/A采用；不移柳眉个案。")
    add_source(114, "教育部道（第四版1968）", "https://dict.revised.moe.edu.tw/dictView.jsp?ID=1968&ver=4", "2026-10-04", h2line + "\n本源仅道的名词2—9构件分义；继承H2之A实读，TP001由本批C/A采用；不替小说指定宗派。")

    cb["ZHOR-018261"]["source_id"] = sid(111)
    cb["ZHOR-018263"]["source_id"] = sid(10)
    cb["ZHOR-018260"]["lineage"] = "modern"

    def member(key):
        return groups[key]["inherited_chain"]["members"][0]

    for key, source_number in [("TP-225", 41), ("TP-410", 50), ("TP-186", 93), ("TP-198", 93)]:
        old = member(key)["external_claims"]
        assert sum(c["source_id"] == sid(source_number) for c in old) == 1
        member(key)["external_claims"] = [c for c in old if c["source_id"] != sid(source_number)]
    magic = next(c for c in member("TP-013")["external_claims"] if source_key(c) == "soul:E01")
    assert magic["source_id"] == sid(47)
    magic["source_id"] = sid(112)

    for number, key in [(113, "H2:S11"), (114, "H2:S12")]:
        c = dict(member("TP-001")["external_claims"][0])
        c["source_id"] = sid(number)
        c["claim_type"] = "established-sense"
        c["lineage"] = "institutional"
        c["claim_text"] = "沿H2已裁分义和当前TP001的限定应用：" + maps["TP-001"]["counter_review_row_verbatim"] + "\n仅以该辞条对应分义作辨义背景，不以另一来源代证。"
        c["notes"] = "来源键：" + key + "；H2之A于2026-10-04实核；当前文学57 C/A明确承接S11—S13，本包装C补齐漏登，未新外查。"
        member("TP-001")["external_claims"].append(c)

    # 012 remains an inherited reviewed comparison, never a positive genealogy.
    for c in member("TP-012")["external_claims"]:
        c["claim_type"] = "form"
        c["claim_text"] = "仅字形／称号辨误，不构成万夫候的正向制度源流。\n" + c["claim_text"]

    # No name-analysis file is delivered by this slice. Do not sign old NAME851.
    assert member("NOM-003326")["name_analysis_ids"] == ["NAME-000851"]
    member("NOM-003326")["name_analysis_ids"] = []

    # Fix actual local contradictions already resolved in locked C/A.
    for key in ["NOM-002484", "NOM-002227"]:
        g = groups[key]
        first = g["in_book_interpretation"].splitlines()[0]
        anchor_text = g["in_book_interpretation"].split("当前生成中文锚：", 1)[1].split("\n锁C逐项解释：", 1)[0]
        structure = "[醍醐]＋[灌顶]；首例保浇注比拟与灵力包裹，不强说每例均顿悟。" if key == "NOM-002484" else "[古道]＋[厅榭]；有名地点，保‘外’，不添园林形制。"
        g["in_book_interpretation"] = first + "\n当前采用本书义与限制：" + maps[key]["counter_review_row_verbatim"] + "\n构形：" + structure + "\n当前生成中文锚：" + anchor_text
    g = groups["NOM-003285"]
    assert "经历梦境后本心不动" in g["in_book_interpretation"]
    g["in_book_interpretation"] = g["in_book_interpretation"].replace("经历梦境后本心不动", "仍在梦境叙事中、县试后本心如旧")

    # Refresh only current positive evidence. Never materialize rejected source
    # records as new evidence; the 32 other groups remain opaque and identical.
    source_claims = {}
    all_current = []
    for key, g in groups.items():
        if g["mode"] != "reuse":
            continue
        m = member(key)
        g["required_claim_ids"] = [cid for cid in g["required_claim_ids"] if cid not in retired_claims]
        m["claim_ids"] = sorted(g["required_claim_ids"])
        current = [cb[cid] for cid in m["claim_ids"]] + m["external_claims"]
        for c in current:
            s = sources[c["source_id"]]
            c["locator"] = s["locator"]
            c["accessed_at"] = s["accessed_at"]
            old_fact = c["evidence_excerpt_or_fact"]
            local = old_fact.split("\n本书当前锚文本：", 1)[-1] if "\n本书当前锚文本：" in old_fact else "见本组local_anchors及完整TP。"
            c["evidence_excerpt_or_fact"] = "当前采用来源资格：" + s["allowed_use"] + "\n本来源仅支持其标题／locator所指义项；同行其他链接不自动归入本claim。\n当前成员反审行：" + maps[key]["counter_review_row_verbatim"] + "\n本书当前锚文本：" + local
            source_claims.setdefault(c["source_id"], []).append(c)
            all_current.append(c)
        m["source_ids"] = sorted({c["source_id"] for c in current})
        # Replace the active preamble, preserving the complete A tail as opaque
        # old bytes; the main task owns its already-authorized assembly removal.
        old_tail = g["limits"].split(TAIL_MARKER, 1)[1]
        g["limits"] = (
            "采用顺序：A明定差分、所锁完整C对应行与来源资格、P未冲突部分。\n"
            "本项A差分摘要：" + maps[key]["a_delta"] + "\n"
            "本项完整C行：" + maps[key]["counter_review_row_verbatim"] + "\n"
            "本组采用来源及限定（各源只承担其确切义项，不据主机升级资格）：\n"
            + "\n".join(c["source_id"] + "／" + source_key(c) + "：" + sources[c["source_id"]]["allowed_use"] for c in current)
            + "\n未采用分支不登记正向claim；原P/C/A按已有evidence锁定位。\n"
            + TAIL_MARKER + old_tail
        )
        g["rationale"] = "输入 " + key + "：消费既有中文独立研究链，本次仅纠正包装。\nA明定差分：" + maps[key]["a_delta"] + "\n锁C完整对应行：" + maps[key]["counter_review_row_verbatim"]
        if key == "TP-012":
            g["rationale"] += "\nreuse仅表示复用已审辨误证据，不计为正向制度源流。"

    unselected = sorted(set(sources) - set(source_claims))
    assert unselected == [sid(n) for n in (17, 21, 41, 93)], unselected
    sources = {k: v for k, v in sources.items() if k in source_claims}
    for key, s in sources.items():
        keys = sorted({source_key(c) for c in source_claims[key]})
        s["notes"] = "当前L115确切来源键：" + "、".join(keys) + "。来源资格与访问日期沿锁定C/A实读；本包装反审未外查，不认证最早出处、直接借用或未核底本。"
    # No external conclusion/source registry row is left unattached.
    assert set(sources) == {c["source_id"] for c in all_current}
    for g0, g1 in zip(old_doc["dispositions"], doc["dispositions"]):
        assert g0["input_ids"] == g1["input_ids"] and g0["mode"] == g1["mode"]
        if g0["mode"] != "reuse":
            assert g0 == g1
        else:
            assert g0["limits"].split(TAIL_MARKER, 1)[1] == g1["limits"].split(TAIL_MARKER, 1)[1]
    doc["notes"] = (
        f"本次包装反审C {ME} 的待裁完整替换片段；原包装P {PRODUCER} runtime仍failed，不倒署completed。"
        "115输入／83 reuse（其中TP012仅辨误）／32其余去向原样继承；无新NOM或新ZHOR。"
        "本片段不提交name-analysis，全部member以空names重算；原宋五德NAME851不获本次称名接受。"
        "根任务须用真实合并names及最终载荷重算PROJECT，不可沿用本投影替未来稿签名。"
        "32组正文未复筛，整体3765范围不完整；本片段不构成正式接受。"
    )
    sys.path.insert(0, str(ROOT / "scripts"))
    import novel_pipeline as pipeline
    tables = {"chinese-origins": claims, "name-analysis": []}
    for g in doc["dispositions"]:
        for m in g.get("inherited_chain", {}).get("members", []):
            assert not m["name_analysis_ids"]
            assert all(set(c) == EIGHT and all(isinstance(v, str) for v in c.values()) for c in m["external_claims"])
            m["projection_sha256"] = pipeline.canonical_payload_sha256(pipeline._m2_external_inherited_member_projection(g, m, tables=tables, source_metadata=sources))

    # Audit the producer's actual old-name projection, without rendering the
    # names table or treating its cultural/naming statements as current evidence.
    old_names = tsv(ROOT / OLD_NAMES)
    old_source_map = {s["source_id"]: s for s in old_sources}
    original_matches, empty_failures = 0, []
    for g in old_doc["dispositions"]:
        for m in g.get("inherited_chain", {}).get("members", []):
            old_projection = pipeline._m2_external_inherited_member_projection(g, m, tables={"chinese-origins": old_claims, "name-analysis": old_names}, source_metadata=old_source_map)
            original_matches += pipeline.canonical_payload_sha256(old_projection) == m["projection_sha256"]
            try:
                pipeline._m2_external_inherited_member_projection(g, m, tables={"chinese-origins": old_claims, "name-analysis": []}, source_metadata=old_source_map)
            except KeyError as error:
                empty_failures.append({"group_id": g["group_id"], "missing_name_id": str(error).strip("'")})
    assert original_matches == 83 and empty_failures == [{"group_id": "M2-SCREEN-L115-0115", "missing_name_id": "NAME-000851"}]

    def tree(d, cs, ss):
        return {"document_metadata": {k: v for k, v in d.items() if k != "dispositions"},
                "dispositions": {g["group_id"]: g for g in d["dispositions"]},
                "chinese-origins": {c["claim_id"]: c for c in cs},
                "sources": {s["source_id"]: s for s in ss}}
    source_rows = sorted(sources.values(), key=lambda s: s["source_id"])
    diff = field_diff(tree(old_doc, old_claims, old_sources), tree(doc, claims, source_rows))
    audit = {
        "counter_task_id_from_thread_started": ME, "producer_task_id_from_thread_started": PRODUCER,
        "producer_runtime_status": request["status"], "producer_runtime_error": request["error"],
        "input_locks": [{"path": p.relative_to(ROOT).as_posix(), "sha256": h} for p, h in LOCKS.items()],
        "input_count": 115, "unique_input_count": len({k for g in doc["dispositions"] for k in g["input_ids"]}),
        "modes": dict(Counter(g["mode"] for g in doc["dispositions"])),
        "nom_owners": len({i for g in doc["dispositions"] for i in g["item_ids"]}),
        "nom_positive_groups": sum(bool(g["item_ids"]) for g in doc["dispositions"] if g["mode"] == "reuse"),
        "tp_positive_groups": sum(not g["item_ids"] for g in doc["dispositions"] if g["mode"] == "reuse"),
        "old_claim_count": 36, "current_claim_count": len(claims), "retired_claim_ids_without_reuse": retired_claims,
        "old_source_count": 110, "old_max_source_suffix": 110, "current_source_count": len(sources),
        "added_source_ids": [sid(i) for i in range(111, 115)], "removed_unused_source_ids": unselected,
        "tp_external_claim_count": sum(len(m["external_claims"]) for g in doc["dispositions"] for m in g.get("inherited_chain", {}).get("members", [])),
        "old_names_rows": len(old_names), "old_projection_matches": original_matches,
        "old_projection_empty_names_failures": empty_failures, "replacement_names_rows": 0,
        "unchanged_other_groups": 32, "positive_C_rows_read": 83,
        "new_external_page_visits": 0, "new_negative_rescreening": 0,
        "full_pool_count": 3765, "full_pool_complete": False, "formal_acceptance": False,
    }
    outputs = {
        "payload/chinese-origins.tsv": tsv_bytes(claims, list(old_claims[0])),
        "payload/sources.tsv": tsv_bytes(source_rows, list(old_sources[0])),
        "payload/input-dispositions.fragment.json": json_bytes(doc),
        "field-diff.json": json_bytes({"baseline_payload_locks": {p.name: h for p, h in LOCKS.items() if p.parent == P / 'payload'}, "changes": diff}),
        "audit-summary.json": json_bytes(audit),
    }
    return outputs, pipeline, doc, claims, sources, old_doc, old_claims, old_sources, old_names


def validation(pipeline, document, claims, source_path, doc_path, names):
    owners = {x["item_id"]: x for x in tsv(ROOT / ITEMS)}
    full_census = pipeline.m2_external_input_census(owners)
    assert len(full_census) == 3765
    keys = {k for g in document["dispositions"] for k in g["input_ids"]}
    assert len(keys) == 115 and keys <= full_census.keys()
    local_census = {k: full_census[k] for k in sorted(keys)}
    selected_owners = {i for g in document["dispositions"] for i in g["item_ids"]}
    local_owners = {i: owners[i] for i in selected_owners}
    anchors = {}
    for line in (ROOT / "build/manifests/paragraphs.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row.get("paragraph_id") and row.get("zh_critical") is not None:
            anchors[row["paragraph_id"]] = row["zh_critical"]
    corpus = pipeline._current_corpus_for_assembly()[4]
    anchors.update({v.volume_id + "#heading": v.heading_critical for v in corpus.volumes})
    anchors.update({u.source_unit_id + "#heading": u.heading_critical for u in corpus.units})
    original_census = pipeline.m2_external_input_census
    try:
        # The only substitution is the explicitly authorized local census.
        pipeline.m2_external_input_census = lambda _owners: local_census
        report = pipeline.validate_m2_external_screening(
            {"source_critical_sha256": CRITICAL, "screening_evidence": {"path": doc_path.relative_to(ROOT).as_posix(), "sha256": sha(doc_path.read_bytes())}},
            CRITICAL, item_owners=local_owners,
            tables={"chinese-origins": claims, "name-analysis": names},
            context_anchors=anchors, research_sources_path=source_path, receipts={"by_id": {}},
        )
    finally:
        pipeline.m2_external_input_census = original_census
    return {"valid": report["valid"], "complete_for_local_scope": report["complete"],
            "disposed_inputs": report["disposed_inputs"], "external_required_inputs": report["external_required_inputs"],
            "external_satisfied_inputs": report["external_satisfied_inputs"], "inherited_group_count": len(report["inherited_group_ids"]),
            "owner_count": len(local_owners), "errors": report["errors"],
            "census": 115, "full_pool": len(full_census), "not_represented_by_this_slice": len(full_census) - 115,
            "names_rows": len(names), "full_pool_complete": False, "formal_acceptance": False}


def deliver(path, content, check):
    resolved = path.resolve()
    assert HERE in resolved.parents
    assert path.name not in {"prompt.txt", "request.json", "stdout.jsonl", "stderr.log", "result.md"}
    if check or (HERE / "main-lock.json").exists():
        assert path.read_bytes() == content, "non-reproducible: " + str(path)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def main():
    check = "--check" in sys.argv
    outputs, pipeline, doc, claims, sources, old_doc, old_claims, old_sources, old_names = build()
    for name, data in outputs.items():
        deliver(HERE / name, data, check)
    original = validation(pipeline, old_doc, old_claims, P / "payload/sources.tsv", P / "payload/input-dispositions.fragment.json", old_names)
    replacement = validation(pipeline, doc, claims, HERE / "payload/sources.tsv", HERE / "payload/input-dispositions.fragment.json", [])
    assert original["valid"] and replacement["valid"], (original, replacement)
    assert original["complete_for_local_scope"] and replacement["complete_for_local_scope"]
    result = {"pipeline_sha256": LOCKS[ROOT / "scripts/novel_pipeline.py"], "producer_with_old_names": original,
              "replacement_with_slice_empty_names": replacement,
              "scope_note": "只缩115 census与48 owners；未改validator判断。原P的局部valid不能发现语义串源；最终合并names需根重算。"}
    deliver(HERE / "validation-report.json", json_bytes(result), check)
    print(json.dumps({"reproducible_check": check, "payload_hashes": {k: sha(v) for k, v in outputs.items() if k.startswith('payload/')}, "validation": result}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
