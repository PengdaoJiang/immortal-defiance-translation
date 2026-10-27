"""Mechanical current M2 negative/exit fragment, never literary acceptance.

Uses already-adjudicated projections and current item anchors. It does not
invent dispositions for pending positive payloads or sign receipt records.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

DISC = "data/nomenclature/discovery/"
LOCKS = {
    "negative": ("build/cli-construction/root-m2-bounded-exclusions-projection-20261004-b/projection.json", "4045553FAE0AB625E82BCC1CFB3749513577D5F548CA4168D8BA552665839239"),
    "tp": ("build/cli-construction/root-m2-tp-no-extra-projection-20261004-b/projection.json", "0961AD64B10F85F2EF1A38C98B68FD4975A57273EA0FEB9141371388E64E869A"),
    "residual": (DISC + "r1-20261004-residual-interfaces.mapping-input.json", "F5AA6FA8FBBBBBF858544924B63198CB14203F05F81A00D516D29C466DB92B8F"),
    "material_A": (DISC + "r1-20261004-material-kind.adjudication.md", "B9E51C03449C0CC33BAD1C719B9D9E5609DE4EF2F646D1A6BCB393995B76151A"),
    "material_C": (DISC + "r1-20261004-material-kind.counter-review.md", "C61033F9E1CDFB5FEDC0725FDC53CDD47FBFEC18A60B904BC816D45874AE27B7"),
    "other_A": (DISC + "r1-20261004-other-kind-form.adjudication.md", "322230770A71B299316AFE9CECF04AADB2AB89378BDF92C3D9FC53732D612FE4"),
    "other_C": (DISC + "r1-20261004-other-kind-form.counter-review.md", "B3E0AB7B20D898E402985C77D573E2AD3B340D45B9426BD6E3067A128B190DE2"),
    "ye_A": (DISC + "r1-20261004-yewuyou-identity.adjudication.md", "FCEA2B995BC50A5BA0854E30DDE3D8EE8589C1FD42DB718D516BC6A729FD1E41"),
    "ye_C": (DISC + "r1-20261004-yewuyou-identity.counter-review.md", "45C9FE5B208063807183C1BFD26447C601DE7C2CBCAFD7E12103E257675056BA"),
}


def ref(key):
    path, digest = LOCKS[key]
    result = {"path": path, "sha256": digest}
    p._m2_locked_reference(result)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    out = (ROOT / args.out).resolve()
    if not out.is_relative_to(ROOT / "build") or out.exists():
        raise ValueError("Use a fresh generated build output directory")
    for key in LOCKS:
        ref(key)
    nom = ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature"
    rows = p._read_exact_tsv_rows(nom / "items.tsv", p.NOMENCLATURE_TABLE_SCHEMAS["items"], label="current items")
    if p.sha256_bytes((nom / "items.tsv").read_bytes()) != "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF":
        raise ValueError("Current reviewed item projection drifted")
    items = {row["item_id"]: row for row in rows}
    census = p.m2_external_input_census(items)
    changed = set()
    for witness in p.M2_EXTERNAL_INPUT_LOCKS[:2]:
        for old in p._read_exact_tsv_rows(p._m2_locked_reference(witness), p.NOMENCLATURE_TABLE_SCHEMAS["items"], label="identity witness"):
            current = items.get(old["item_id"])
            if current is not None and (any(current[k] != old[k] for k in ("zh_form", "kind")) or (current["research_status"] == "deprecated" and old["research_status"] != "deprecated")):
                changed.add(old["item_id"])
    anchors = {}
    for filename, id_key, text_key, suffix in (
        ("paragraphs.jsonl", "paragraph_id", "zh_critical", ""),
        ("paratext.jsonl", "paragraph_id", "zh_critical", ""),
        ("source-units.jsonl", "source_unit_id", "heading_critical", "#heading"),
        ("volumes.jsonl", "volume_id", "heading_critical", "#heading"),
    ):
        for line in (ROOT / "build/manifests" / filename).read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            anchors[record[id_key] + suffix] = p.sha256_text(record[text_key])

    def anchor_locks(ids):
        values = {items[key[5:]]["context_anchor"] if key.startswith("item:") else census[key]["anchor"] for key in ids}
        return [{"anchor": anchor, "sha256": anchors[anchor]} for anchor in sorted(values)]

    negative = p.load_json(p._m2_locked_reference(ref("negative")))
    tp = p.load_json(p._m2_locked_reference(ref("tp")))
    groups = []
    split_ids = []
    for original in negative["dispositions"]:
        required = [key for key in original["input_ids"] if key[5:] in changed]
        remainder = [key for key in original["input_ids"] if key not in required]
        for ids in ([remainder] if remainder else []) + [[key] for key in required]:
            group = copy.deepcopy(original)
            group["input_ids"] = ids
            group["item_ids"] = [key[5:] for key in ids]
            group["local_anchors"] = anchor_locks(ids)
            if len(ids) == 1 and ids[0] in required:
                item_id = ids[0][5:]
                group["group_id"] += "-ID-" + item_id
                group["identity_change"] = True
                group["in_book_interpretation"] = items[item_id]["notes"]
                group["evidence"] += [ref(key) for key in ("material_A", "material_C", "other_A", "other_C")]
                split_ids.append(item_id)
            groups.append(group)
    for original in tp["dispositions"]:
        group = copy.deepcopy(original)
        group["local_anchors"] = anchor_locks(group["input_ids"])
        groups.append(group)
    residual = p.load_json(p._m2_locked_reference(ref("residual")))
    for old in residual["historical_exits"]:
        item_id = old["input_id"]
        if items[item_id]["research_status"] != "deprecated":
            raise ValueError(f"Historical exit has active item: {item_id}")
        keys = ("ye_A", "ye_C") if item_id == "NOM-000813" else ()
        evidence = [ref(key) for key in keys] if keys else [residual["locked_evidence"][key] for key in ("retirement_C", "retirement_A")]
        groups.append({
            "group_id": "M2-SCREEN-EXIT-" + item_id,
            "input_ids": ["item:" + item_id], "mode": "historical-exit", "item_ids": [],
            "required_claim_ids": [], "evidence": evidence,
            "local_anchors": anchor_locks(["item:" + item_id]),
            "destination": old["destination"], "identity_change": True,
            "rationale": old["evidence_locator"],
            "limits": old.get("limit", "依确切C/A的同指与当地适用限度继承，不扩大为全书自由互换。"),
        })
    ids = [key for group in groups for key in group["input_ids"]]
    if len(ids) != 1725 or len(ids) != len(set(ids)):
        raise ValueError("Expected 1485 + 224 + 16 unique actual dispositions")
    for group in groups:
        for reference in group["evidence"]:
            p._m2_locked_reference(reference)
    checked = sorted({key for check in negative["actual_prior_checks"] for key in check["checked_input_ids"]})
    negative_ids = {key for group in negative["dispositions"] for key in group["input_ids"]}
    if len(checked) != 27 or not set(checked) <= negative_ids:
        raise ValueError("Actual prior limited review scope drifted")
    document = {
        "dispositions": groups,
        "notes": "Only already-adjudicated negative/TP-no-extra/historical exits; no invented positive dispositions, current PROJECT checks or receipts.",
        "actual_prior_negative_checked_input_ids": checked,
        "actual_prior_negative_unchecked_input_ids": sorted(negative_ids - set(checked)),
        "identity_split_item_ids": sorted(split_ids),
        "pending_input_ids": sorted(set(census) - set(ids)),
        "counts": {"input_total": len(census), "fragment_inputs": len(ids), "groups": len(groups), "identity_splits": len(split_ids)},
        "locks": {key: ref(key) for key in LOCKS},
    }
    out.mkdir(parents=True)
    p.write_json(out / "input-dispositions.fragment.json", document)
    prior_hash = "E32D51DD6AABAD758811C1184CD7CFA0253AC7C8406CC56917D1B3D4AF4F7504"
    prior = {"path": f"data/editorial/history/m2-chinese-nomenclature-snapshot-{prior_hash}.json", "sha256": prior_hash}
    p._m2_locked_reference(prior)
    critical = "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00"
    screening = {
        "schema_version": 2, "source_critical_sha256": critical,
        "input_locks": list(p.M2_EXTERNAL_INPUT_LOCKS),
        "tp_source_migration": {
            "from_critical_sha256": p.M2_EXTERNAL_TP_CRITICAL,
            "to_critical_sha256": critical,
            "evidence": [tp["locks"][key] for key in ("migration", "early_review", "late_review", "adjudication")],
            "rationale": "继承TP总裁第7节及完整所锁S/C：191用当前炼魂，228/183当前战星野且不前置推断；187邻段不扩梦境机制。其他明确不变关系随锁定裁稿消费，不重审TP/M1。",
        },
        "prior_snapshot": prior, "dispositions": groups,
        "notes": "未完成的候选片段：只含1725既裁负向/TP无需另查/历史退出；不为其余2040输入虚造去向或签收。",
    }
    screening_path = out / "input-dispositions.partial.json"
    p.write_json(screening_path, screening)
    p.write_json(out / "manifest.partial.json", {
        "schema_version": 2, "acceptance_profile": p.M2_EXTERNAL_PROFILE,
        "source_layer": "zh-critical", "source_critical_sha256": critical,
        "inventory_frozen": False, "chinese_research_complete": False,
        "english_naming_complete": False, "external_novel_translations": "excluded",
        "screening_evidence": {"path": screening_path.relative_to(ROOT).as_posix(), "sha256": p.sha256_bytes(screening_path.read_bytes())},
        "notes": "Current construction draft, incomplete positive payloads and PROJECT acceptance. Retained legacy tables are evidence history, not fresh acceptance; later adjudications govern adopted meanings.",
    })
    print(json.dumps(document["counts"], ensure_ascii=False))


if __name__ == "__main__":
    main()
