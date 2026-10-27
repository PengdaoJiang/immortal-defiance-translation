"""Mechanically preserve 224 already-adjudicated TP no-extra dispositions.

This is a build fragment, not formal acceptance, new screening, or a receipt.
It does not remove shared cultural interfaces retained by the locked C/A.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.novel_pipeline import m2_external_tp_anchor
D = "data/nomenclature/discovery/"
LOCKS = {
    "early_review": (D + "r1-20261004-tp-001-213-external-screening.counter-review.md", "33B891D29011096E474E802A78E3211CAC81A799DA98EB983CDE48DD59621E1F"),
    "late_review": (D + "r1-20261004-tp-214-427-external-screening.counter-review.md", "45EE6381A32B9BBB6855D8FE7E8C95587F3D65D82E1F0FCC71B42167BB044A1D"),
    "adjudication": (D + "r1-20261004-tp-external-screening.adjudication.md", "6EB57910D4573507DF1331C8DD8BA7911BFA034919BE424C00FCA8993C0E57DF"),
    "migration": (D + "r1-20261003-tp-current-source-consumption.producer.md", "94AA69768357272F03EB85D28251EBC8E8984444871C0C10AFDDB0AFF7BC26D1"),
    "tp_json": ("build/translation-preparation/tp4-v2/materials-v2.json", "63F8DE753FA0C0A5712690B37E68D6F939BDC94499AC5735198A8FC1319C5805"),
    "tp_readable": ("docs/research/translation-preparation/tp4-materials-v2.md", "2D6E648355D54C5C0E4A5FCBD32E350E6BFD27077868D9CB48089AED1CCF71E6"),
    "paragraphs": ("build/manifests/paragraphs.jsonl", "86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB"),
    "critical": ("build/zh-critical.txt", "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00"),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def reference(key):
    path, digest = LOCKS[key]
    return {"path": path, "sha256": digest}


def project():
    texts = {}
    for key, (path, expected) in LOCKS.items():
        raw = (ROOT / path).read_bytes()
        if sha(raw) != expected:
            raise ValueError(f"input drift: {key}")
        texts[key] = raw.decode("utf-8-sig")
    entries = {e["id"]: e for e in json.loads(texts["tp_json"])["entries"]}
    if len(entries) != 427:
        raise ValueError("TP input census differs")
    paragraphs = {p["paragraph_id"]: p for p in map(json.loads, texts["paragraphs"].splitlines())}
    groups, seen = [], set()

    def add(gid, members, reasoning, review_key):
        if not members or seen.intersection(members) or not set(members) <= entries.keys():
            raise ValueError(f"duplicate or unknown input: {gid}")
        seen.update(members)
        anchors = {}
        for item in members:
            anchor = m2_external_tp_anchor(entries[item])
            text = paragraphs[anchor]["zh_critical"]
            anchors[anchor] = sha(text.encode("utf-8"))
        groups.append({
            "group_id": gid,
            "input_ids": members,
            "item_ids": [],
            "mode": "no-additional-external",
            "required_claim_ids": [],
            "evidence": [reference(k) for k in (review_key, "adjudication", "migration", "tp_json", "tp_readable")],
            "local_anchors": [{"anchor": key, "sha256": value} for key, value in sorted(anchors.items())],
            "destination": None,
            "rationale": reasoning,
            "limits": "仅本TP当前用途无需另加外源；不免除既有条目的其他义项，不断言无文化背景或穷尽检索。共享接口及AF047至D758具体消费限制依锁定C/A全文。",
            "later_translation_guidance": "保持对应TP全文及C/A修正，不将声音、视角、修辞和当地分指提示强制新建名物；后续词族已有背景可共享，主标签不删接口。",
        })

    early = []
    for line in texts["early_review"].splitlines():
        cells = [v.strip() for v in line.strip().strip("|").split("|")]
        if len(cells) == 3 and re.fullmatch(r"N\d{2}", cells[0]):
            members = re.findall(r"TP-\d{3}", cells[1])
            early.extend(members)
            add("M2-SCREEN-TP-EARLY-" + cells[0], members, cells[2], "early_review")
    if len(early) != 93 or len(groups) != 7:
        raise ValueError("early reviewed negative partition differs")
    late = []
    reasons = []
    for line in texts["late_review"].splitlines():
        cells = [v.strip() for v in line.strip().strip("|").split("|")]
        if len(cells) == 3 and re.fullmatch(r"TP-\d{3}", cells[0]) and cells[1] == "保留":
            late.append(cells[0])
            reasons.append(cells[0] + "：" + cells[2])
    if len(late) != 131:
        raise ValueError("late reviewed negative partition differs")
    add("M2-SCREEN-TP-LATE-RETAINED", late, "；".join(reasons), "late_review")
    if len(seen) != 224:
        raise ValueError("combined negative coverage differs")
    return {
        "artifact_type": "mechanical-tp-no-extra-projection",
        "acceptance_state": "not-accepted-not-a-receipt-or-project-control",
        "locks": {key: reference(key) for key in LOCKS},
        "dispositions": groups,
        "actual_prior_checks": [{"group_id": g["group_id"], "checked_input_ids": g["input_ids"]} for g in groups],
        "review_scope_note": "这224条的需求去向在现有TP筛选C/A中已有明确审查；不是本脚本或新任务重读TP，也不外推到1485条目负向池。",
        "remaining_screened_tp_ids": sorted(set(entries) - seen),
        "counts": {"tp_total": 427, "no_extra": 224, "early": 93, "late": 131, "groups": 8, "other_tp": 203},
        "assembly_limits": ["保留全部原共享词族接口，最终挂接另据其既裁结论，不从无额外标签推断不含文化背景。", "最终PROJECT由实际任务绑定此后组合，不冒充旧P/C/A签过未来载荷。", "其余203为已筛选的复用和入选项，本片段不代表其研究未完成或已正式装配。"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    out = args.out.resolve()
    if not out.is_relative_to((ROOT / "build/cli-construction").resolve()) or out.exists():
        raise ValueError("output must be a new build/cli-construction subdirectory")
    payload = project()
    out.mkdir(parents=True)
    target = out / "projection.json"
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\r\n")
    print(json.dumps({"path": str(target), "sha256": sha(target.read_bytes()), **payload["counts"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
