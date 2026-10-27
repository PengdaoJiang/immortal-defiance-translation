#!/usr/bin/env python3
"""Rebuild and verify the four-input F198 attachment repair, read-only."""
from __future__ import annotations

import copy
import csv
import hashlib
import importlib
import io
import json
import sys
from pathlib import Path
from typing import Any


JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
SOURCE_JOB = ROOT / "build/cli-construction/resume-m2-four198-counter-20261004-h/job-01"
SOURCE_PAYLOAD = SOURCE_JOB / "payload"
CURRENT = ROOT / "build/staging/m2-external-20261004-current-candidate"
IDS = ("NOM-000459", "NOM-000640", "NOM-003191", "NOM-001309")
NEW_CLAIM_IDS = ("ZHOR-016892", "ZHOR-016893", "ZHOR-016894", "ZHOR-016895")
LOCKS = {
    "before/chinese-origins.tsv": "13DBA1B646CF123531FCE0361C5A3F5780BCB6E8CBDB6B75A0B7175F77DAD043",
    "before/sources.tsv": "0995B31B2499BA22446B79EE8A0287A584F38A2DFF0FD4F9306B7D6A01AF191A",
    "before/input-dispositions.fragment.json": "6AFBD9942E3B38DBFCE74D9F2519980239ED6CB00E95C1D3770EC65F346C5AE8",
    "four198-counter-review.md": "955427B1FFDEE46C10F9B34410C59429ECE6D98DE9168005FD1C09E80392F3DD",
    "four-cultural.mechanical-draft.json": "BE53592BB30930196CC6F097ECD683484485B057A2371384AB028876B6E1EE1D",
    "geographic-remaining.counter-review.md": "614D4034A3C12E0E8807EC463A2D5E3D65FB61B75894C262836EFB7A5B493BC8",
    "geographic-remaining.adjudication.md": "8C8CDD3749B28F062F0180D11BB8C6515F2192BFDA7A39D1A51EE2B02C360504",
    "mythic-remaining.counter-review.md": "E079EB91F40A08DD10995AA3C2651FFA634B80BD25294283EDD4D36EB57AB4E8",
    "mythic-remaining.adjudication.md": "D3FE1BF55E4318E75AA1402FC3E906F3DF4B96B6F9180B32117A2B710762B438",
    "idiom-culture-five.adjudication.md": "FB3F9453BAAFF77717C25D5D2B5F40C07D8F00BF21A3288B16413F3F2D99B054",
    "pipeline": "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294",
    "base-items": "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF",
    "base-forms": "4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04",
    "D758": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
}
INPUT_FILES = {
    "chinese-origins.tsv": SOURCE_PAYLOAD / "chinese-origins.tsv",
    "sources.tsv": SOURCE_PAYLOAD / "sources.tsv",
    "input-dispositions.fragment.json": SOURCE_PAYLOAD / "input-dispositions.fragment.json",
}
OUTPUT_NAMES = (
    "payload/chinese-origins.tsv",
    "payload/sources.tsv",
    "payload/input-dispositions.fragment.json",
    "exact-diff.json",
    "validation.json",
    "handoff.md",
    "artifact-hashes.json",
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def canonical(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if not reader.fieldnames:
            raise ValueError(f"TSV header missing: {path}")
        return list(reader.fieldnames), list(reader)


def write_tsv_rows(header: list[str], rows: list[dict[str, str]]) -> str:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=header, delimiter="\t", lineterminator="\n", extrasaction="raise")
    writer.writerows(rows)
    return stream.getvalue()


def locked(path: Path, expected: str, label: str) -> None:
    actual = sha(path.read_bytes())
    if actual != expected:
        raise ValueError(f"locked input hash mismatch for {label}: {actual} != {expected}")


def verify_locks() -> dict[str, str]:
    checked: dict[str, str] = {}
    for filename, key in (
        ("chinese-origins.tsv", "before/chinese-origins.tsv"),
        ("sources.tsv", "before/sources.tsv"),
        ("input-dispositions.fragment.json", "before/input-dispositions.fragment.json"),
    ):
        locked(INPUT_FILES[filename], LOCKS[key], key)
        checked[key] = LOCKS[key]
    fixed = {
        "four198-counter-review.md": SOURCE_JOB / "counter-review.md",
        "four-cultural.mechanical-draft.json": ROOT / "data/nomenclature/discovery/r1-20261004-four-cultural.mechanical-draft.json",
        "geographic-remaining.counter-review.md": ROOT / "data/nomenclature/discovery/r1-20261004-geographic-remaining.counter-review.md",
        "geographic-remaining.adjudication.md": ROOT / "data/nomenclature/discovery/r1-20261004-geographic-remaining.adjudication.md",
        "mythic-remaining.counter-review.md": ROOT / "data/nomenclature/discovery/r1-20261004-mythic-remaining.counter-review.md",
        "mythic-remaining.adjudication.md": ROOT / "data/nomenclature/discovery/r1-20261004-mythic-remaining.adjudication.md",
        "idiom-culture-five.adjudication.md": ROOT / "data/nomenclature/discovery/r1-20261003-idiom-culture-five.adjudication.md",
        "pipeline": ROOT / "scripts/novel_pipeline.py",
        "base-items": CURRENT / "nomenclature/items.tsv",
        "base-forms": CURRENT / "nomenclature/forms.tsv",
        "D758": ROOT / "build/zh-critical.txt",
    }
    for label, path in fixed.items():
        locked(path, LOCKS[label], label)
        checked[label] = LOCKS[label]
    return checked


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def build_payloads() -> dict[str, str]:
    verify_locks()
    origins_path = INPUT_FILES["chinese-origins.tsv"]
    origin_header, origin_rows = read_tsv(origins_path)
    source_header, source_rows = read_tsv(INPUT_FILES["sources.tsv"])
    fragment = load_json(INPUT_FILES["input-dispositions.fragment.json"])
    by_claim = {row["claim_id"]: row for row in origin_rows}
    if len(by_claim) != len(origin_rows):
        raise ValueError("duplicate claim ID in locked origins payload")
    if set(NEW_CLAIM_IDS) & set(by_claim):
        raise ValueError("new claim ID already exists; do not reuse a retired number")

    plan = (
        {
            "item_id": "NOM-000459", "claim_id": "ZHOR-016892", "group_id": "M2-SCREEN-F198-0011",
            "source_key": "EXT-01", "source_id": "SRC-M2-F198-0044", "template": "ZHOR-016760",
            "source_label": "道教文化中心资料库 EXT-01 罗天大醮",
            "local_limit": "保“大罗”构件的仙道高天／仪礼语域识别价值；NOM-000459仍是唯一活动中文星体研究项。342归返仍属王林设想；文化背景不确定该星体的命名先后、所有权、出生地或入宗事实。",
            "notes": "本条仅恢复锁定C geographic-remaining第24行、A第23行已采用的EXT-01限保背景。EXT-01是道教文化中心的机构专业参考，不是所引古籍校本；只用作“大罗”构件的高天／仙道语域，不把小说星体并作大罗天或仪式对象。原访问日2026-10-04；本任务未重访外源。",
        },
        {
            "item_id": "NOM-000640", "claim_id": "ZHOR-016893", "group_id": "M2-SCREEN-F198-0026",
            "source_key": "EXT-01", "source_id": "SRC-M2-F198-0044", "template": "ZHOR-016774",
            "source_label": "道教文化中心资料库 EXT-01 罗天大醮",
            "local_limit": "只保“罗天”构件的宗教语域识别价值。题中罗天所指仍是小说星域；保留第七卷卷题及王林以许木之名扬名的当地用途，不另造登天或醮仪叙事。",
            "notes": "本条仅恢复锁定C geographic-remaining第26行、A第23行已采用的EXT-01限保背景。EXT-01是道教文化中心的机构专业参考，不是所引古籍校本；页面把“罗天”置于特定仪礼语境并联系大罗天，只作构件语域，不把小说星域等同仪礼或大罗天实体。原访问日2026-10-04；本任务未重访外源。",
        },
        {
            "item_id": "NOM-003191", "claim_id": "ZHOR-016894", "group_id": "M2-SCREEN-F198-0158",
            "source_key": "EXT-06", "source_id": "SRC-M2-F198-0047", "template": "ZHOR-016791",
            "source_label": "中国哲学书电子化计划 EXT-06 三神山辞书检索返回",
            "local_limit": "仅保“蓬莱”构件的神山名形／仙境语感识别价值；赛事场地、下注、生死斗及胜者取宝均依小说，不以辞书转引解释“乱法”机制或赋予仪式身份。",
            "notes": "本条仅恢复锁定C geographic-remaining第44行、A第25行已采用的EXT-06限保背景。2026-10-04直开失败；当时仅取得完整辞书检索释义及带省略号的《史记·封禅书》摘引，未读原典全篇、未校本。只取蓬莱神山意象，不认定小说地理或直接借篇；本任务未重访外源。",
        },
        {
            "item_id": "NOM-001309", "claim_id": "ZHOR-016895", "group_id": "M2-SCREEN-F198-0055",
            "source_key": "DP", "source_id": "SRC-MOE-REVISED", "template": None,
            "source_label": "教育部《重编国语辞典修订本》“大鵬”ID40573",
            "local_limit": "只保“鹏”这一传说巨鸟构件的称名回声，可与本地速度叙述并看；不判速度得名原因、鲲化鹏、神禽身份或作者取名动机。昆字不校为鲲，七彩记忆排名仍依小说内证。",
            "notes": "本条仅恢复锁定C mythic-remaining第106行、A第30行及其所引2026-10-03 A-MOE-DAPENG限保结论。复用现有SRC-MOE-REVISED；教育部历史语文辞书ID40573记录传说巨鸟并附《吴都赋》书证，书证仍是辞书转引，不记作本任务亲核古籍底本。只取“鹏”构件称名回声，不迁入鲲化鹏、金翅或志向寓意。原访问日2026-10-03；本任务未重访外源。",
        },
    )
    additions: list[dict[str, str]] = []
    for spec in plan:
        if spec["template"]:
            row = copy.deepcopy(by_claim[spec["template"]])
            row["claim_id"] = spec["claim_id"]
            row["item_id"] = spec["item_id"]
            row["notes"] = spec["notes"]
        else:
            url = "https://dict.revised.moe.edu.tw/dictView.jsp?ID=40573&la=0&powerMode=0"
            fact = "教育部辞书“大鵬”ID40573释为传说巨鸟，并附《吴都赋》辞书书证；此处仅支撑鹏这一传说巨鸟构件的称名背景。"
            row = {
                "claim_id": spec["claim_id"], "item_id": spec["item_id"],
                "claim_type": "established-sense", "lineage": "classical",
                "claim_text": fact, "source_id": spec["source_id"], "locator": url,
                "evidence_excerpt_or_fact": fact, "accessed_at": "2026-10-03",
                "evidence_receipt_id": "", "status": "supported", "notes": spec["notes"],
            }
        if row["source_id"] != spec["source_id"] or row["status"] != "supported":
            raise ValueError(f"claim template source/status mismatch for {spec['item_id']}")
        additions.append(row)

    disposition_by_item = {
        group["item_ids"][0]: group
        for group in fragment["dispositions"]
        if len(group.get("item_ids", [])) == 1
    }
    _, current_sources = read_tsv(CURRENT / "research/sources.tsv")
    _, current_origins = read_tsv(CURRENT / "nomenclature/chinese-origins.tsv")
    _, current_names = read_tsv(CURRENT / "nomenclature/name-analysis.tsv")
    current_sources = merge_rows(current_sources, source_rows, "source_id")
    current_origins = merge_rows(current_origins, origin_rows + additions, "claim_id")
    source_metadata = {row["source_id"]: row for row in current_sources}
    projection_tables = {"chinese-origins": current_origins, "name-analysis": current_names}
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    pipeline = importlib.import_module("scripts.novel_pipeline")

    def exact_line(path: Path, line_number: int) -> tuple[str, str]:
        lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        if not 1 <= line_number <= len(lines):
            raise ValueError(f"locked line out of range: {path}:{line_number}")
        selected = lines[line_number - 1]
        return selected.rstrip("\r\n"), sha(selected.encode("utf-8"))

    geo_c = ROOT / "data/nomenclature/discovery/r1-20261004-geographic-remaining.counter-review.md"
    geo_a = ROOT / "data/nomenclature/discovery/r1-20261004-geographic-remaining.adjudication.md"
    mythic_c = ROOT / "data/nomenclature/discovery/r1-20261004-mythic-remaining.counter-review.md"
    mythic_a = ROOT / "data/nomenclature/discovery/r1-20261004-mythic-remaining.adjudication.md"
    a_lines = {
        ("geographic", 23): exact_line(geo_a, 23)[0],
        ("geographic", 25): exact_line(geo_a, 25)[0],
        ("mythic", 30): exact_line(mythic_a, 30)[0],
    }
    chain_templates = {
        "geographic": copy.deepcopy(disposition_by_item["NOM-000634"]["inherited_chain"]),
        "mythic": copy.deepcopy(disposition_by_item["NOM-000819"]["inherited_chain"]),
    }
    target_scope = {
        "NOM-000459": ("geographic", geo_c, 24, 23),
        "NOM-000640": ("geographic", geo_c, 26, 23),
        "NOM-003191": ("geographic", geo_c, 44, 25),
        "NOM-001309": ("mythic", mythic_c, 106, 30),
    }
    for spec in plan:
        group = disposition_by_item.get(spec["item_id"])
        if not group or group["group_id"] != spec["group_id"]:
            raise ValueError(f"locked disposition missing for {spec['item_id']}")
        if (group["mode"] != "no-additional-external" or group["required_claim_ids"]
                or "inherited_chain" in group):
            raise ValueError(f"target is not the declared packaging omission: {spec['item_id']}")
        group["mode"] = "reuse"
        group["required_claim_ids"] = [spec["claim_id"]]
        group["rationale"] = group["rationale"].replace(
            "C source keys=；C source roles=；",
            f"C source keys={spec['source_key']}；C source roles={spec['source_key']}:limited-adopt；",
        )
        negative_clause = "撤挂、排误、比较、screening-only或不追加均不升级为positive external claim；不声称穷尽查无源。"
        positive_clause = "仅恢复所锁C原限保、A明确采用的构件背景；不扩大作者来源、身份或小说当地事实，不重开其他输入筛查。"
        if negative_clause not in group["rationale"]:
            raise ValueError(f"rationale sentinel changed for {spec['item_id']}")
        group["rationale"] = group["rationale"].replace(negative_clause, positive_clause)

        chain_kind, counter_path, counter_line, adjudication_line = target_scope[spec["item_id"]]
        chain = copy.deepcopy(chain_templates[chain_kind])
        c_excerpt, c_line_sha = exact_line(counter_path, counter_line)
        a_excerpt = a_lines[(chain_kind, adjudication_line)]
        chain["adjudication"]["disposition_excerpt"] = a_excerpt
        member = copy.deepcopy(chain["members"][0])
        member["item_id"] = spec["item_id"]
        member["claim_ids"] = [spec["claim_id"]]
        member["source_ids"] = [spec["source_id"]]
        member["name_analysis_ids"] = sorted(
            row["name_analysis_id"] for row in current_names
            if row["item_id"] == spec["item_id"] and row["status"] in {"reviewed", "approved"}
        )
        member["local_anchors"] = copy.deepcopy(group["local_anchors"])
        member["adjudication_excerpt"] = a_excerpt
        member["projection_sha256"] = "0" * 64
        member["input_ids"] = copy.deepcopy(group["input_ids"])
        member["external_claims"] = []
        member["reviewed_scope"] = {
            "artifact": copy.deepcopy(chain["counter_review"]["artifact"]),
            "start_line": counter_line,
            "end_line": counter_line,
            "sha256": c_line_sha,
        }
        chain["members"] = [member]
        projection = pipeline._m2_external_inherited_member_projection(
            group, member, tables=projection_tables, source_metadata=source_metadata
        )
        member["projection_sha256"] = pipeline.canonical_payload_sha256(projection)
        group["inherited_chain"] = chain

    existing_notes = fragment["notes"]
    stale_note = "NOM-000459/000640/003191/001309与原限保标签冲突，未展开研究或补完整包装，不能将本片段全198文学通过；见counter-review.md。"
    if stale_note not in existing_notes:
        raise ValueError("fragment note no longer identifies the four known omissions")
    fragment["notes"] = existing_notes.replace(
        "本次C修订仅供独立A审理；77项原非正向只核最小去向。" + stale_note,
        "本次修订只恢复NOM-000459/000640/003191/001309原限保、A采用而漏挂的来源与claim；不重研、不重开77项负向核对。此片段仍仅覆盖198项，不是PROJECT、正式装配或M2接受。",
    )

    if [row["claim_id"] for row in additions] != list(NEW_CLAIM_IDS):
        raise ValueError("claim allocation order drifted")
    new_origin_text = write_tsv_rows(origin_header, additions)
    old_origin_text = origins_path.read_text(encoding="utf-8")
    if not old_origin_text.endswith("\n"):
        old_origin_text += "\n"
    origins_text = old_origin_text + new_origin_text
    sources_text = INPUT_FILES["sources.tsv"].read_text(encoding="utf-8")
    fragment_text = json.dumps(fragment, ensure_ascii=False, indent=2) + "\n"
    return {
        "payload/chinese-origins.tsv": origins_text,
        "payload/sources.tsv": sources_text,
        "payload/input-dispositions.fragment.json": fragment_text,
    }


def build_exact_diff(payloads: dict[str, str]) -> dict[str, Any]:
    before_origins = read_tsv(INPUT_FILES["chinese-origins.tsv"])[1]
    after_origins = list(csv.DictReader(io.StringIO(payloads["payload/chinese-origins.tsv"]), delimiter="\t"))
    before_sources = read_tsv(INPUT_FILES["sources.tsv"])[1]
    after_sources = list(csv.DictReader(io.StringIO(payloads["payload/sources.tsv"]), delimiter="\t"))
    before_fragment = load_json(INPUT_FILES["input-dispositions.fragment.json"])
    after_fragment = json.loads(payloads["payload/input-dispositions.fragment.json"])
    before_groups = {g["group_id"]: g for g in before_fragment["dispositions"]}
    after_groups = {g["group_id"]: g for g in after_fragment["dispositions"]}
    target_gids = {f"M2-SCREEN-F198-{n}" for n in ("0011", "0026", "0055", "0158")}
    old_by_id = {r["claim_id"]: r for r in before_origins}
    new_by_id = {r["claim_id"]: r for r in after_origins}
    payload_hashes = {name: sha(text.encode("utf-8")) for name, text in payloads.items()}
    deltas = []
    for group_id in sorted(target_gids):
        old, new = before_groups[group_id], after_groups[group_id]
        old_members = old.get("inherited_chain", {}).get("members", [{}])
        old_member = old_members[0] if old_members else {}
        new_member = new["inherited_chain"]["members"][0]
        deltas.append({
            "group_id": group_id,
            "item_id": new["item_ids"][0],
            "mode": {"before": old["mode"], "after": new["mode"]},
            "required_claim_ids": {"before": old["required_claim_ids"], "after": new["required_claim_ids"]},
            "inherited_chain_added": "inherited_chain" not in old and "inherited_chain" in new,
            "claim_ids": {"before": old_member.get("claim_ids", []), "after": new_member["claim_ids"]},
            "source_ids": {"before": old_member.get("source_ids", []), "after": new_member["source_ids"]},
            "rationale_sha256": {
                "before": sha(old["rationale"].encode("utf-8")),
                "after": sha(new["rationale"].encode("utf-8")),
            },
            "C_reviewed_scope": new_member["reviewed_scope"],
            "A_disposition_excerpt_sha256": sha(new_member["adjudication_excerpt"].encode("utf-8")),
        })
    added_claims = [
        {"claim_id": claim_id, "item_id": new_by_id[claim_id]["item_id"],
         "source_id": new_by_id[claim_id]["source_id"],
         "row_sha256": sha(canonical(new_by_id[claim_id]).encode("utf-8"))}
        for claim_id in NEW_CLAIM_IDS
    ]
    unchanged_groups = all(
        before_groups[group_id] == after_groups[group_id]
        for group_id in before_groups.keys() - target_gids
    )
    old_claims_unchanged = all(new_by_id.get(claim_id) == row for claim_id, row in old_by_id.items())
    only_four_claims_added = set(new_by_id) - set(old_by_id) == set(NEW_CLAIM_IDS)
    sources_equal = before_sources == after_sources
    source_bytes_equal = INPUT_FILES["sources.tsv"].read_bytes() == payloads["payload/sources.tsv"].encode("utf-8")
    non_notes_top_level_equal = all(
        before_fragment[key] == after_fragment[key]
        for key in before_fragment.keys() - {"notes", "dispositions"}
    )
    if not all((unchanged_groups, old_claims_unchanged, only_four_claims_added, sources_equal, source_bytes_equal, non_notes_top_level_equal)):
        raise ValueError("payload diff exceeds the four requested inputs or approved claim additions")
    return {
        "status": "proposed-not-accepted",
        "scope": "NOM-000459, NOM-000640, NOM-003191, NOM-001309 only",
        "before_payload_sha256": {name: LOCKS[f"before/{Path(name).name}"] for name in INPUT_FILES},
        "after_payload_sha256": payload_hashes,
        "changed_dispositions": deltas,
        "added_claims": added_claims,
        "added_source_rows": [],
        "reused_source_ids": [
            {"item_id": "NOM-000459", "source_key": "EXT-01", "source_id": "SRC-M2-F198-0044"},
            {"item_id": "NOM-000640", "source_key": "EXT-01", "source_id": "SRC-M2-F198-0044"},
            {"item_id": "NOM-003191", "source_key": "EXT-06", "source_id": "SRC-M2-F198-0047"},
            {"item_id": "NOM-001309", "source_key": "DP", "source_id": "SRC-MOE-REVISED"},
        ],
        "unchanged_checks": {
            "other_194_disposition_groups_structurally_equal": unchanged_groups,
            "all_preexisting_claim_rows_structurally_equal": old_claims_unchanged,
            "exactly_four_new_claim_rows": only_four_claims_added,
            "all_source_rows_structurally_equal": sources_equal,
            "sources_tsv_byte_equal_to_before": source_bytes_equal,
            "non_note_fragment_header_fields_equal": non_notes_top_level_equal,
            "Chinese item/form fields_proposed_changes": [],
        },
        "locks": {
            "four198_C": LOCKS["four198-counter-review.md"],
            "mechanical_graph": LOCKS["four-cultural.mechanical-draft.json"],
            "geographic_C": LOCKS["geographic-remaining.counter-review.md"],
            "geographic_A": LOCKS["geographic-remaining.adjudication.md"],
            "mythic_C": LOCKS["mythic-remaining.counter-review.md"],
            "mythic_A": LOCKS["mythic-remaining.adjudication.md"],
            "earlier_Dapeng_A": LOCKS["idiom-culture-five.adjudication.md"],
        },
    }


def merge_rows(base: list[dict[str, str]], extra: list[dict[str, str]], key: str) -> list[dict[str, str]]:
    merged = {row[key]: row for row in base}
    if len(merged) != len(base):
        raise ValueError(f"duplicate {key} in base validation table")
    for row in extra:
        existing = merged.get(row[key])
        if existing is not None and existing != row:
            raise ValueError(f"conflicting {key} while preparing read-only pipeline validation: {row[key]}")
        merged[row[key]] = row
    return list(merged.values())


def run_bounded_standard_check(expected_fragment: str, payload_root: Path | None = None) -> dict[str, Any]:
    payload_root = payload_root or JOB
    fragment_path = payload_root / "payload/input-dispositions.fragment.json"
    if not fragment_path.is_file():
        raise ValueError("write the proposed fragment with apply_patch before requesting standard validation")
    fragment_bytes = fragment_path.read_bytes()
    if fragment_bytes != expected_fragment.encode("utf-8"):
        raise ValueError("written fragment differs from reproducible after payload")
    fragment = json.loads(fragment_bytes)
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    pipeline = importlib.import_module("scripts.novel_pipeline")
    if sha((ROOT / "scripts/novel_pipeline.py").read_bytes()) != LOCKS["pipeline"]:
        raise ValueError("pipeline changed after the pinned preflight")

    item_header, all_items = read_tsv(CURRENT / "nomenclature/items.tsv")
    del item_header
    target_ids = {item_id for group in fragment["dispositions"] for item_id in group["item_ids"]}
    item_owners = {row["item_id"]: row for row in all_items if row["item_id"] in target_ids}
    if set(item_owners) != target_ids:
        raise ValueError("one or more F198 target items are absent from the pinned current items table")

    _, forms = read_tsv(CURRENT / "nomenclature/forms.tsv")
    _, base_origins = read_tsv(CURRENT / "nomenclature/chinese-origins.tsv")
    _, proposal_origins = read_tsv(payload_root / "payload/chinese-origins.tsv")
    _, base_sources = read_tsv(CURRENT / "research/sources.tsv")
    _, proposal_sources = read_tsv(payload_root / "payload/sources.tsv")
    _, names = read_tsv(CURRENT / "nomenclature/name-analysis.tsv")
    tables = {
        "items": all_items, "forms": forms,
        "chinese-origins": merge_rows(base_origins, proposal_origins, "claim_id"),
        "sources": merge_rows(base_sources, proposal_sources, "source_id"),
        "name-analysis": names,
    }

    _, _, _, _, corpus, critical_sha = pipeline._current_corpus_for_assembly()
    if critical_sha != LOCKS["D758"]:
        raise ValueError("pipeline corpus is not the pinned D758 critical text")
    anchors = {p.paragraph_id: p.zh_critical for p in [*corpus.paratext_paragraphs, *corpus.paragraphs]}
    anchors.update({f"{v.volume_id}#heading": v.heading_critical for v in corpus.volumes})
    anchors.update({f"{u.source_unit_id}#heading": u.heading_critical for u in corpus.units})

    declared_inputs = {input_id for group in fragment["dispositions"] for input_id in group["input_ids"]}
    real_census = pipeline.m2_external_input_census
    def scoped_census(owners: dict[str, dict[str, str]]) -> dict[str, dict[str, Any]]:
        full = real_census(owners)
        absent = declared_inputs - set(full)
        if absent:
            raise ValueError(f"F198 inputs absent from exact locked census: {sorted(absent)[:8]}")
        return {key: full[key] for key in sorted(declared_inputs)}

    source_path = CURRENT / "research/sources.tsv"
    original_reader = pipeline._read_exact_tsv_rows
    def union_source_reader(path: Path, *args: Any, **kwargs: Any) -> list[dict[str, str]]:
        rows = original_reader(path, *args, **kwargs)
        if kwargs.get("label") == "M2 inherited source registry":
            return merge_rows(rows, proposal_sources, "source_id")
        return rows

    pipeline.m2_external_input_census = scoped_census
    pipeline._read_exact_tsv_rows = union_source_reader
    try:
        manifest = {
            "source_critical_sha256": LOCKS["D758"],
            "screening_evidence": {
                "path": (fragment_path.relative_to(ROOT)).as_posix(),
                "sha256": sha(fragment_bytes),
            },
        }
        receipt_report = pipeline.validate_task_receipts(ROOT / "data/governance/task-receipts.tsv")
        result = pipeline.validate_m2_external_screening(
            manifest, LOCKS["D758"], item_owners=item_owners, tables=tables,
            context_anchors=anchors, research_sources_path=source_path,
            receipts=receipt_report,
        )
    finally:
        pipeline.m2_external_input_census = real_census
        pipeline._read_exact_tsv_rows = original_reader
    return {
        "validator": "scripts.novel_pipeline.validate_m2_external_screening",
        "pipeline_sha256": LOCKS["pipeline"],
        "scope": "198 declared F198 inputs only; the unchanged standard validator's census input was bounded to the exact declared IDs. This is not the 3765-item project check.",
        "valid": result["valid"], "complete_within_bounded_scope": result["complete"],
        "input_total": result["input_total"], "disposed_inputs": result["disposed_inputs"],
        "external_required_inputs": result["external_required_inputs"],
        "external_satisfied_inputs": result["external_satisfied_inputs"],
        "identity_review_group_ids": result["identity_review_group_ids"],
        "inherited_groups_checked": len(result["inherited_group_ids"]),
        "errors": result["errors"],
        "task_receipt_registry_valid_read_only": receipt_report.get("valid"),
    }


def build_validation(payloads: dict[str, str], diff: dict[str, Any]) -> dict[str, Any]:
    standard = run_bounded_standard_check(payloads["payload/input-dispositions.fragment.json"])
    before_fragment = (SOURCE_PAYLOAD / "input-dispositions.fragment.json").read_text(encoding="utf-8")
    baseline = run_bounded_standard_check(before_fragment, SOURCE_JOB)
    target_groups = {f"M2-SCREEN-F198-{number}" for number in ("0011", "0026", "0055", "0158")}
    baseline_errors = set(baseline["errors"])
    final_errors = set(standard["errors"])
    introduced_errors = sorted(final_errors - baseline_errors)
    removed_errors = sorted(baseline_errors - final_errors)
    target_errors = sorted(
        error for error in standard["errors"]
        if error.split("/", 1)[0].split(":", 1)[0] in target_groups
    )
    fragment = json.loads(payloads["payload/input-dispositions.fragment.json"])
    final_groups = {g["item_ids"][0]: g for g in fragment["dispositions"] if len(g["item_ids"]) == 1}
    required = {
        "NOM-000459": ("ZHOR-016892", "SRC-M2-F198-0044"),
        "NOM-000640": ("ZHOR-016893", "SRC-M2-F198-0044"),
        "NOM-003191": ("ZHOR-016894", "SRC-M2-F198-0047"),
        "NOM-001309": ("ZHOR-016895", "SRC-MOE-REVISED"),
    }
    attachments_correct = all(
        final_groups[item]["mode"] == "reuse"
        and final_groups[item]["required_claim_ids"] == [claim]
        and final_groups[item]["inherited_chain"]["members"][0]["claim_ids"] == [claim]
        and final_groups[item]["inherited_chain"]["members"][0]["source_ids"] == [source]
        for item, (claim, source) in required.items()
    )
    structural_ok = (
        standard["valid"] and standard["complete_within_bounded_scope"]
        and standard["input_total"] == 198 and standard["disposed_inputs"] == 198
        and attachments_correct and not diff["added_source_rows"]
        and diff["unchanged_checks"]["other_194_disposition_groups_structurally_equal"]
        and diff["unchanged_checks"]["all_preexisting_claim_rows_structurally_equal"]
        and diff["unchanged_checks"]["all_source_rows_structurally_equal"]
    )
    return {
        "status": "proposed-not-accepted",
        "valid_for_declared_F198_scope": structural_ok,
        "scope": {"declared_inputs": 198, "target_inputs_repaired": 4, "untouched_disposition_groups": 194},
        "standard_pipeline_check": standard,
        "baseline_comparison": {
            "baseline_payload": "completed F198 C before payload, byte-locked by the declared source payload hashes",
            "baseline_standard_pipeline_valid": baseline["valid"],
            "baseline_errors": baseline["errors"],
            "final_error_set_unchanged": not introduced_errors and not removed_errors,
            "introduced_errors": introduced_errors,
            "removed_errors": removed_errors,
            "repaired_target_groups_error_free": not target_errors,
            "repaired_target_group_errors": target_errors,
        },
        "source_and_claim_attachments_correct": attachments_correct,
        "exact_diff_sha256": sha((json.dumps(diff, ensure_ascii=False, indent=2) + "\n").encode("utf-8")),
        "locked_current_dependencies": verify_locks(),
        "full_project_status_from_current_execution_entry": {
            "m2_current_draft_covered_inputs": 3027,
            "m2_full_input_universe": 3765,
            "m2_missing_inputs": 738,
            "stage_accepted": False,
            "note": "This four-input proposal is not formally integrated. The bounded 198-input validator result does not certify or complete the full 3765-input pool.",
        },
        "formal_receipt_created": False,
        "project_receipt_created": False,
        "items_or_forms_changed": False,
        "english_candidates_or_translation_created": False,
    }


def build_handoff(payloads: dict[str, str], diff: dict[str, Any], validation: dict[str, Any]) -> str:
    hashes = {name: sha(text.encode("utf-8")) for name, text in payloads.items()}
    diff_hash = sha((json.dumps(diff, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    validation_hash = sha((json.dumps(validation, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return f"""# F198 四项原限保挂接恢复｜job-01 交接

## 处理结果

仅恢复 NOM-000459、NOM-000640、NOM-003191、NOM-001309 的现有 A/C 正向限保结论。四项由 `no-additional-external` 改为 `reuse`，补四条中文外部 claim，并在原继承链成员中补对应 claim/source ID。没有重访来源，没有扩查其他77项，也没有改 items/forms。

| 输入 | 复用来源 | 新 claim | 保留边界 |
| --- | --- | --- | --- |
| NOM-000459 大罗星 | EXT-01 / `SRC-M2-F198-0044` | `ZHOR-016892` | 仅“大罗”构件的仙道高天／仪礼语域；星体身份、命名先后、所有权仍由小说及旧裁决定。 |
| NOM-000640 名震罗天 | EXT-01 / `SRC-M2-F198-0044` | `ZHOR-016893` | 仅“罗天”构件语域；题中所指仍为小说星域，不补登天或醮仪叙事。 |
| NOM-003191 蓬莱乱法 | EXT-06 / `SRC-M2-F198-0047` | `ZHOR-016894` | 仅蓬莱神山名形；赛事及“乱法”机制不由辞书转引解释。 |
| NOM-001309 昆鹏 | DP / `SRC-MOE-REVISED` | `ZHOR-016895` | 仅“鹏”这一传说巨鸟构件；不判得名原因、鲲化鹏、神禽身份或作者取名动机。 |

SRC-MOE-REVISED 是项目现有教育部辞典源 ID；前三项复用已在本F198载荷登记的源 ID。没有新建 source row。昆鹏所用条目 URL、原访问日2026-10-03及辞书转引资格保存在新增 claim 行。所有源事实沿原锁定C/A，不是本任务重访。

## 锁、产物与校验

- 受审F198 C全文锁：`{LOCKS['four198-counter-review.md']}`。恢复依据为该C末两节和四条明定输入。
- 原 geographic C/A：`{LOCKS['geographic-remaining.counter-review.md']}` / `{LOCKS['geographic-remaining.adjudication.md']}`；mythic C/A：`{LOCKS['mythic-remaining.counter-review.md']}` / `{LOCKS['mythic-remaining.adjudication.md']}`。
- 四项结构化P/C/A映射锁：`{LOCKS['four-cultural.mechanical-draft.json']}`；昆鹏的来源资格另由原 `A-MOE-DAPENG` 裁文锁定：`{LOCKS['idiom-culture-five.adjudication.md']}`。
- 新载荷SHA256：origins `{hashes['payload/chinese-origins.tsv']}`；sources `{hashes['payload/sources.tsv']}`；fragment `{hashes['payload/input-dispositions.fragment.json']}`。
- 精确差分SHA256：`{diff_hash}`。复现校验SHA256：`{validation_hash}`。完整清单见 `artifact-hashes.json`。
- 已调用锁定pipeline的 `validate_m2_external_screening`，将输入限定为此F198确切198条。标准校验 valid={str(validation['standard_pipeline_check']['valid']).lower()}、complete={str(validation['standard_pipeline_check']['complete_within_bounded_scope']).lower()}、disposed={validation['standard_pipeline_check']['disposed_inputs']}/198。原C before与本稿错误集完全相同：原有10个其他组的 name-analysis membership 错误仍在，新增错误0、撤销错误0；四目标组无pipeline错误。因此全198局部标准结果仍为valid=false，本job不报标准校验通过，也不触碰这10组。详见 `validation.json` 的 `baseline_comparison`；这不是阶段接受。

## 接续边界

本稿仅供下一真实独立C审当前四项及新增挂接，再由独立A明确裁定。M2当前整池仍是3027/3765，缺738项；本提案未进入根装配、未创建PROJECT或receipt、未改变M2状态。77项负向仍保持原有限查漏边界。M3仍 blocked；不进入M3、M4、TP5或翻译。

本稿不自填本任务task_id或receipt。宿主按本job的 `thread.started` 记录绑定真实生产者身份；不使用owner或继承环境ID代签。
"""


def render_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def derived_artifacts() -> dict[str, str]:
    payloads = build_payloads()
    diff = build_exact_diff(payloads)
    validation = build_validation(payloads, diff)
    handoff = build_handoff(payloads, diff, validation)
    artifacts = {
        **payloads,
        "exact-diff.json": render_json(diff),
        "validation.json": render_json(validation),
        "handoff.md": handoff,
    }
    hash_manifest = {
        "status": "proposed-not-accepted",
        "before_inputs": verify_locks(),
        "outputs": {name: sha(text.encode("utf-8")) for name, text in artifacts.items()},
        "generator_sha256": sha(Path(__file__).read_bytes()),
        "self_hash_note": "artifact-hashes.json is excluded from its own output hash map to avoid a circular digest.",
    }
    artifacts["artifact-hashes.json"] = render_json(hash_manifest)
    return artifacts


def print_lines(text: str, start: int, end: int) -> None:
    lines = text.splitlines()
    if start < 0 or end < start or start > len(lines):
        raise ValueError("invalid line slice")
    selected = lines[start:min(end, len(lines))]
    if selected:
        sys.stdout.write("\n".join(selected) + "\n")


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: revise_payload.py list | emit <artifact> <start-line> <end-line> | verify")
        return 2
    command = sys.argv[1]
    if command == "list":
        payloads = build_payloads()
        for name, content in payloads.items():
            print(f"{name}\tlines={len(content.splitlines())}\tsha256={sha(content.encode('utf-8'))}")
        return 0
    if command == "emit":
        if len(sys.argv) != 5:
            raise ValueError("emit needs artifact, start-line (inclusive), end-line (exclusive)")
        name = sys.argv[2]
        start, end = int(sys.argv[3]), int(sys.argv[4])
        if name in {"payload/chinese-origins.tsv", "payload/sources.tsv", "payload/input-dispositions.fragment.json"}:
            text = build_payloads()[name]
        else:
            text = derived_artifacts()[name]
        print_lines(text, start, end)
        return 0
    if command == "verify":
        artifacts = derived_artifacts()
        failures = []
        for name, expected in artifacts.items():
            path = JOB / name
            if not path.is_file():
                failures.append(f"missing {name}")
            elif path.read_bytes() != expected.encode("utf-8"):
                failures.append(f"byte mismatch {name}")
        if failures:
            print(json.dumps({"valid": False, "errors": failures}, ensure_ascii=False))
            return 1
        print(json.dumps({"valid": True, "checked": sorted(artifacts), "sha256": {name: sha((JOB/name).read_bytes()) for name in artifacts}}, ensure_ascii=False))
        return 0
    raise ValueError(f"unknown command: {command}")


if __name__ == "__main__":
    raise SystemExit(main())
