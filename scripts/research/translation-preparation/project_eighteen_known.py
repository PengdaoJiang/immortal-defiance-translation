"""Prepare the eighteen adjudicated additions, not a formal acceptance writer."""
import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

INPUT = "data/nomenclature/discovery/r1-20261004-eighteen-known.mechanical-draft.json"
LOCKS = {
    INPUT: "147962ACD098CA26C248604941D18B2BF8A00E6DA0366B95376A6A6C509BF3D4",
    "data/nomenclature/discovery/r1-20261003-seven-new-idioms.adjudication.md": "66277DF463C0977EBEABD804F495D97D8D35E079BC1C56220FB66062E7542032",
    "data/nomenclature/discovery/r1-20261003-eleven-found-cultural-inputs.adjudication.md": "886CB3ED29B7E24988717D835F1D9D39E76E4C1E62FB6EA670E0C88E5145B4EF",
    "data/research/sources.tsv": "E546C05DE99EA08F48C4BF4BAA974474D565754E0E9A4E2A577AF5DCAB41CE66",
    "data/nomenclature/items.tsv": "72ACEAC00A61C131B08EDC2E6A11D80F6FB79BF9706DC5CEB0732B663CC3DB7F",
    "build/staging/m2-repair-20260828-candidate/nomenclature/items.tsv": "A47C164CD62E64C4E46A5F843E80A66B28F9D628A7A68D76B303B8EA21DB7048",
    "build/staging/m2-repair-20260828-candidate/nomenclature/chinese-origins.tsv": "A90018740A2E475041C18C6D2AC60E1844398900F3E587443DF4CF5829EA9000",
    "build/manifests/paragraphs.jsonl": "86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB",
}
OUT = ROOT / "build/cli-construction/root-m2-eighteen-known-projection-20261004-b"


def tsv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def prepare():
    for path, digest in LOCKS.items():
        assert p.sha256_bytes((ROOT / path).read_bytes()) == digest, path
    draft = p.load_json(ROOT / INPUT)
    assert len(draft["objects"]) == 18
    wanted = {r["candidate_anchor"]["context_anchor"] for r in draft["objects"]}
    paragraphs = {}
    with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if row["paragraph_id"] in wanted:
                paragraphs[row["paragraph_id"]] = row
    assert wanted == set(paragraphs)
    registry = {r["source_id"]: r for r in tsv(ROOT / "data/research/sources.tsv")}
    source_map = {}
    source_rows = []
    for proposed in draft["source_keys"]:
        old = proposed["source_id"]
        if proposed["binding"] == "existing-registry-row":
            # The draft's summary is not a replacement for the registry row.
            source_map[old] = old
            continue
        new = old.replace("SRC-TMP-", "SRC-M2-20261004-")
        assert new not in registry
        row = {k: proposed[k] for k in p.RESEARCH_SOURCE_HEADER}
        row["source_id"] = new
        if old == "SRC-TMP-CYUT-DNT1509":
            row["source_kind"] = "scripture-edition"
        if old == "SRC-TMP-CWA-HUJIANGFENG":
            row.update(tier="authoritative-reference", source_kind="institutional-reference", authority_level="scholarly")
            row["notes"] += " 本后继按有署名、出处可定位的机构转载参考登记，不声称本链另行核实同行评议程序。"
        source_map[old] = new
        source_rows.append(row)
    items = []
    claims = []
    allocation = []
    next_claim = 7208  # 7199--7207 belong to the separately locked three-social input.
    for index, obj in enumerate(draft["objects"], 3341):
        row = {k: obj["item_row_candidate"][k] for k in p.NOMENCLATURE_TABLE_SCHEMAS["items"]}
        row["item_id"] = f"NOM-{index:06}"
        row["alignment_issue_ids"] = ";".join(row["alignment_issue_ids"])
        row["research_status"] = "zh-researching"
        # These are explicit routing proposals, not newly accepted judgments.
        row.update(depth="D" if obj["zh_form"] == "青霖之血" else "B",
                   cultural_density="low" if obj["zh_form"] == "青霖之血" else "medium",
                   mistranslation_risk="high" if obj["zh_form"] in {"禁脔", "无情之道", "衣钵", "灵台"} else "medium",
                   recurrence_scope="chapter" if obj["zh_form"] == "青霖之血" else "cross-volume")
        a = obj["candidate_anchor"]
        para = paragraphs[a["context_anchor"]]
        assert para["critical_sha256"] == a["current_critical_sha256"]
        assert obj["zh_form"] in para["zh_critical"]
        supplement = ""
        if obj["zh_form"] == "怜香惜玉":
            supplement = " 依十一项A第8节，1044P43—44同时保留不反抗则不强行破开的条件。"
        elif obj["zh_form"] == "衣钵":
            supplement = " 依十一项A第7节，397P62—64为赵国传闻，取得木雕后可为嫡系弟子，并有有缘者与神识守护条件，非已完成授徒。"
        row["notes"] = obj["minimal_novel_sense"] + " " + row["notes"] + supplement
        row["notes"] += " 完整限定沿七项／十一项锁定P/C/A及本机械稿；类别、深度、密度、范围和风险是待最终绑定复核的登记提案，非新验收。"
        items.append(row)
        allocation.append({"item_key": obj["item_key"], "item_id": row["item_id"], "zh_form": row["zh_form"]})
        for original in [obj["local_claim"], *obj["external_claims"]]:
            claim = {k: original.get(k, "") for k in p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"]}
            claim.update(claim_id=f"ZHOR-{next_claim:06}", item_id=row["item_id"], source_id=source_map[original["source_id"]], status="proposed", evidence_receipt_id="")
            if claim["claim_type"] == "novel-sense":
                claim["notes"] += supplement
            if "ID=68185" in claim["locator"]:
                claim["claim_type"] = "form"
            claims.append(claim)
            next_claim += 1
    assert len(claims) == 44 and next_claim == 7252
    for folder in (ROOT / "data/nomenclature", ROOT / "build/staging/m2-repair-20260828-candidate/nomenclature"):
        old_items = tsv(folder / "items.tsv")
        assert not ({r["item_id"] for r in items} & {r["item_id"] for r in old_items})
        assert not ({r["zh_form"] for r in items} & {r["zh_form"] for r in old_items})
        assert not ({r["claim_id"] for r in claims} & {r["claim_id"] for r in tsv(folder / "chinese-origins.tsv")})
    return items, claims, source_rows, allocation


def main():
    items, claims, sources, allocation = prepare()
    outputs = {}
    for name, rows, fields in (("items.tsv", items, p.NOMENCLATURE_TABLE_SCHEMAS["items"]),
                               ("chinese-origins.tsv", claims, p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"]),
                               ("sources.tsv", sources, p.RESEARCH_SOURCE_HEADER)):
        assert all(set(row) == set(fields) and all(isinstance(v, str) and not any(c in v for c in "\t\r\n") for v in row.values()) for row in rows)
        buffer = io.StringIO(newline="")
        writer = csv.DictWriter(buffer, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        outputs[name] = buffer.getvalue().encode("utf-8")
    outputs["allocation.json"] = (json.dumps(allocation, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    report = {"status": "mechanical-fragments-not-accepted", "original_helper_status": "timeout-with-draft-not-completed",
              "input_locks": LOCKS, "items": 18, "claims": 44, "new_source_rows": 8, "forms": 0,
              "reserved_item_ids": "NOM-003341--NOM-003358", "reserved_claim_ids": "ZHOR-007208--ZHOR-007251",
              "output_hashes": {name: p.sha256_bytes(value) for name, value in outputs.items()},
              "limits": "Routing fields/source metadata remain binding proposals. Prior real literary P/C/A are inherited, not re-signed. No formal table/receipt/gate changed; no complete M2 claim."}
    outputs["projection-result.json"] = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    for name, content in outputs.items():
        path = OUT / name
        if path.exists():
            assert path.read_bytes() == content, path
        else:
            path.write_bytes(content)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
