"""Project the already-adjudicated 1,485 exclusions; never accepts or writes ledgers.

Only exact membership, source locks and existing anchors are transformed here.
Literary content remains in the locked P/C/A documents. The final assembler must
reconcile changed item identities/anchors and bind actual current task receipts.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
DISCOVERY = "data/nomenclature/discovery/"
LOCKS = {
    "first": ("build/cli-construction/resume-m2-items-first-screening-20261003-a/job-01/screening.md", "783296CCDA029FCF962363E501BA78A29713B08E3052F692D9E856460CFFB120"),
    "first_successor": (DISCOVERY + "r1-20261004-items-0001-1100-external-screening.successor.md", "55B3D2D23CB60D4058D497D4CDBBFE34E858BABA379369325A8B2837DD019453"),
    "first_json": (DISCOVERY + "r1-20261004-items-0001-1100-external-screening.dispositions.json", "222BE9C4A7CB54628B3D37783822B7785591C022C828B241505F658E41EA8E9E"),
    "middle": (DISCOVERY + "r1-20261004-items-1101-2200-external-screening.producer.md", "BAA673756F72F8FF7BE2D0DB0013EDC87CF66FA5F572D4DA66968FA78F5BF873"),
    "late": (DISCOVERY + "r1-20261004-items-2201-3317-external-screening.producer.md", "338E8397AE81ACC84AA3B8D32D04F9A6B34931EB8421A85CBE25DCB159070398"),
    "tail": ("build/cli-construction/resume-m2-tail-twenty-20261004-a/job-01/screening.md", "4551D8C85BA224B184ABDB191A9F1740436FD56D8216F3108FFDF546CC826192"),
    "tail_json": ("build/cli-construction/resume-m2-tail-twenty-20261004-a/job-01/screening-dispositions.json", "2EF4320ADB376AF1D27E59F6F6EC6EC57C0D030E582EA2A9709E8330E49EBCDA"),
    "tail_successor": (DISCOVERY + "r1-20261004-items-3318-3337-external-screening.successor.md", "CD3028BBFEA9B929579B3DA9BE27C3778C60F7B809BE809EC3B25020100805B0"),
    "review": (DISCOVERY + "r1-20261004-bounded-exclusions.counter-review.md", "CB43D47E864333A0632F14BFB0A37137EC070E022CCF1CB5624F1B5062CEC7DD"),
    "adjudication": (DISCOVERY + "r1-20261004-bounded-exclusions.adjudication.md", "80DF839E555D2A01B01CF68F47EF5AA9D3BAEB53135379A99B20A87A4D5AA519"),
    "positive_transfer": (DISCOVERY + "r1-20261004-five-local-gaps.adjudication.md", "13FA8C51A8E5C956C5C9610DFF4B9888E58EF8AB7CABE5C59640B0A909FFC6E4"),
    "items": ("build/staging/m2-repair-20260828-candidate/nomenclature/items.tsv", "A47C164CD62E64C4E46A5F843E80A66B28F9D628A7A68D76B303B8EA21DB7048"),
    "paragraphs": ("build/manifests/paragraphs.jsonl", "86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB"),
    "paratext": ("build/manifests/paratext.jsonl", "2F4F0903AF2A8308A7E7A96248DFC41B52C4304E703CF436B609CCFACCF157F6"),
    "units": ("build/manifests/source-units.jsonl", "8DCBAE75A03321343D21F290B8DA3E9B5262866D620DCB47FC9A3C8D095E9E20"),
    "volumes": ("build/manifests/volumes.jsonl", "7AF50FDDF0B3C4DC26473CA1BD4D2BC1EBA2B66218B885553C27046AD4DE3180"),
}
PRODUCERS = {
    "first": "01a102c7-cca7-7d82-a8e1-8585b3d48f5b",
    "middle": "01a10261-31d0-70c3-805f-77bd22f6572b",
    "late": "01a10261-31d0-7240-9837-eafa4bb99881",
    "tail": "01a102eb-9cfd-7e52-a92b-2c9d62d1ed19",
}
TRANSFERRED = {"NOM-000698", "NOM-001109"}


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def reference(key):
    path, sha = LOCKS[key]
    return {"path": path, "sha256": sha}


def read_locked():
    texts = {}
    for key, (path, expected) in LOCKS.items():
        raw = (ROOT / path).read_bytes()
        if digest(raw) != expected:
            raise ValueError(f"locked input drift: {key}")
        texts[key] = raw.decode("utf-8-sig")
    return texts


def extract_negative_sections(text):
    sections = []
    for match in re.finditer(r"^### (N\d{2})[^\n]*\n(?P<body>.*?)(?=^#{1,3} |\Z)", text, re.M | re.S):
        lines = re.findall(r"^完整成员[：:](.+)$", match["body"], re.M)
        if len(lines) != 1:
            raise ValueError(f"ambiguous membership line: {match[1]}")
        members = re.findall(r"NOM-\d{6}", lines[0])
        if not members or len(members) != len(set(members)):
            raise ValueError(f"empty/duplicate members: {match[1]}")
        sections.append((match[1], members))
    return sections


def project():
    texts = read_locked()
    items = {row["item_id"]: row for row in csv.DictReader(texts["items"].splitlines(), delimiter="\t")}
    anchors = {}
    for key, id_key, text_key, suffix in (
        ("paragraphs", "paragraph_id", "zh_critical", ""),
        ("paratext", "paragraph_id", "zh_critical", ""),
        ("units", "source_unit_id", "heading_critical", "#heading"),
        ("volumes", "volume_id", "heading_critical", "#heading"),
    ):
        for line in texts[key].splitlines():
            row = json.loads(line)
            anchors[row[id_key] + suffix] = digest(row[text_key].encode("utf-8"))

    raw_sections = {}
    for batch, count, section_count in (("first", 500, 12), ("middle", 422, 5), ("late", 558, 11)):
        sections = extract_negative_sections(texts[batch])
        members = [item for _, ids in sections for item in ids]
        if len(sections) != section_count or len(members) != count or len(set(members)) != count:
            raise ValueError(f"{batch}: original negative coverage differs")
        raw_sections[batch] = sections
    first_json = json.loads(texts["first_json"])["dispositions"]["no-additional-external"]
    if set(first_json) != {item for _, ids in raw_sections["first"] for item in ids}:
        raise ValueError("first markdown / frozen JSON membership differs")

    tail_json = json.loads(texts["tail_json"])
    tail_ids = [key for key, value in tail_json.items() if value["disposition"] == "no_additional_research"]
    # The locked successor and A explicitly change only 3322 to no-extra.
    if "NOM-003322" in tail_ids:
        raise ValueError("tail predecessor no longer has expected historical state")
    tail_ids.append("NOM-003322")
    if len(tail_ids) != 7 or len(set(tail_ids)) != 7:
        raise ValueError("tail successor membership differs")
    raw_sections["tail"] = [("N01", sorted(tail_ids))]

    review_match = re.search(r"`checked_input_ids`.*?```text\s*(.*?)```", texts["review"], re.S)
    if not review_match:
        raise ValueError("actual checked scope not found")
    original_checked = set(re.findall(r"NOM-\d{6}", review_match[1]))
    if len(original_checked) != 29 or not TRANSFERRED <= original_checked:
        raise ValueError("review checked scope differs")
    checked = original_checked - TRANSFERRED
    projected, check_map, seen, original_sets = [], [], set(), {}
    for batch, sections in raw_sections.items():
        original_sets[batch] = sorted(item for _, ids in sections for item in ids)
        extras = {"first": ["first_successor", "first_json"], "tail": ["tail_successor", "tail_json"]}.get(batch, [])
        evidence = [reference(key) for key in [batch, *extras, "review", "adjudication", "positive_transfer"]]
        for section, members in sections:
            current = sorted(set(members) - TRANSFERRED)
            if seen.intersection(current) or not set(current) <= set(items):
                raise ValueError("duplicate/unknown projected input")
            seen.update(current)
            group_id = f"M2-SCREEN-NEG-{batch.upper()}-{section}"
            local = {}
            for item in current:
                # The A explicitly accepts this current first-name interface.
                anchor = "SU-001740-P0024" if item == "NOM-003337" else items[item]["context_anchor"]
                if anchor not in anchors:
                    raise ValueError(f"unknown current source anchor: {item} {anchor}")
                local[anchor] = anchors[anchor]
            projected.append({
                "group_id": group_id,
                "input_ids": [f"item:{item}" for item in current],
                "mode": "no-additional-external",
                "item_ids": current,
                "required_claim_ids": [],
                "evidence": evidence,
                "local_anchors": [{"anchor": key, "sha256": value} for key, value in sorted(local.items())],
                "destination": None,
                "rationale": f"沿锁定{batch}生产稿{section}完整理由及逐项最低书内义，消费有限反审与裁定；不是绝无外源或整项N1完成。",
                "limits": "当前字段／锚仍须与最终条目组合核对。共享母词背景不得抹去，未独立查漏成员不冒通过。"
            })
            actual = sorted(checked.intersection(current))
            if actual:
                check_map.append({"group_id": group_id, "checked_input_ids": [f"item:{item}" for item in actual]})
    if len(projected) != 29 or len(seen) != 1485 or sum(len(row["checked_input_ids"]) for row in check_map) != 27:
        raise ValueError("final negative projection coverage differs")
    if len(seen - checked) != 1458:
        raise ValueError("unchecked count differs")
    return {
        "artifact_type": "mechanical-bounded-exclusions-projection",
        "acceptance_state": "not-accepted-not-a-receipt-or-project-control",
        "locks": {key: reference(key) for key in LOCKS},
        "existing_literary_tasks": {"producers": PRODUCERS, "counter_reviewer": "01a10305-5528-7660-ad73-50cf13c80ba8", "adjudicator": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"},
        "dispositions": projected,
        "actual_prior_checks": check_map,
        "original_checked_item_ids": sorted(original_checked),
        "transferred_to_positive": sorted(TRANSFERRED),
        "counts": {"original_negative": 1487, "current_negative": 1485, "groups": 29, "current_negative_checked": 27, "current_negative_unchecked": 1458},
        "assembly_limits": [
            "这是已裁排除成员的机械投影，不替未来PROJECT/N1载荷代签旧任务。",
            "原输入共享母词义和反审具体改正仍由确切锁稿完整承接，不复制为无文化义。",
            "3337首锚按A固定1740P24；服色制度证据12P21不替换各颜色本来的首称锚。",
            "未纳入其他正向研究撤挂成员、TP或新输入；它们须按各自已裁链另外合并。",
            "最终identity变化、源疑、状态、notes与项目审链另按既有标准程序核，不在此通过。",
        ],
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
    print(json.dumps({"path": str(target), "sha256": digest(target.read_bytes()), **payload["counts"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
