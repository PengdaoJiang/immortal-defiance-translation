"""Bounded, read-only-input export for the seven declared M4 samples.

Run from the repository root with: python build/native-construction/m4-input-inventory-20261018/prepare_inputs.py
No translation, naming judgment, acceptance, or formal write is performed.
"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
INPUTS = {}

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def read(path):
    b = (ROOT / path).read_bytes()
    INPUTS[path] = {"path": path, "sha256": sha(b), "bytes": len(b)}
    return b.decode("utf-8-sig")

def js(path):
    return json.loads(read(path))

def table(path):
    return list(csv.DictReader(read(path).splitlines(), delimiter="\t"))

def write(name, text):
    (OUT / name).write_text(text, encoding="utf-8", newline="\n")

def write_json(name, value):
    write(name, json.dumps(value, ensure_ascii=False, indent=2) + "\n")

def main():
    old_path = "data/editorial/history/m4-before-restart-20261018/pilot-approval.json"
    old = js(old_path)
    declaration_path = "data/editorial/history/pilot-declared-matrix-20261018.json"
    declaration = js(declaration_path)
    assert INPUTS[declaration_path]["sha256"] == "E5E27EC5A62CC5357829A22537811ABF5979148424505FA52F2C5D1AF160B270"
    samples = old["samples"]
    assert [(s["sample_id"], s["source_paragraph_ids"]) for s in samples] == [(s["sample_id"], s["source_paragraph_ids"]) for s in declaration["samples"]]
    units = {}
    for line_no, line in enumerate(read("build/manifests/source-units.jsonl").splitlines(), 1):
        r = json.loads(line)
        r["_manifest_line"] = line_no
        units[r["source_unit_id"]] = r
    ordinal_units = {u["ordinal"]: u for u in units.values()}
    selected_units = {s["source_unit_id"] for s in samples}
    context_units = set()
    for uid in selected_units:
        for delta in (-1, 0, 1):
            if units[uid]["ordinal"] + delta in ordinal_units:
                context_units.add(ordinal_units[units[uid]["ordinal"] + delta]["source_unit_id"])
    paras = {}
    by_unit = {u: [] for u in context_units}
    for line_no, line in enumerate(read("build/manifests/paragraphs.jsonl").splitlines(), 1):
        # Full manifest is a mechanical dependency; retain only the bounded 21 units.
        r = json.loads(line)
        if r["source_unit_id"] not in context_units:
            continue
        assert sha(r["zh_critical"].encode("utf-8")) == r["critical_sha256"]
        r["_manifest_line"] = line_no
        r["_manifest_record_sha256"] = sha(line.encode("utf-8"))
        paras[r["paragraph_id"]] = r
        by_unit[r["source_unit_id"]].append(r)
    comparisons = []
    for s in samples:
        assert all(p in paras for p in s["source_paragraph_ids"])
        assert len(s["source_paragraph_ids"]) == len({p for t in s["target_segments"] for p in t["source_paragraph_ids"]})
        u = units[s["source_unit_id"]]
        comparisons.append({"sample_id": s["sample_id"], "source_unit_id": s["source_unit_id"], "paragraph_ids": s["source_paragraph_ids"], "old_unit_sha256": s["source_unit_critical_sha256"], "current_unit_sha256": u["critical_sha256"], "same_unit_hash": s["source_unit_critical_sha256"] == u["critical_sha256"], "current_paragraphs": [{"paragraph_id": pid, "critical_sha256": paras[pid]["critical_sha256"], "manifest_line": paras[pid]["_manifest_line"], "source_line": paras[pid]["source_line"], "patch_ids": paras[pid]["patch_ids"]} for pid in s["source_paragraph_ids"]]})
    write_json("source-comparison.json", comparisons)
    def packet(chosen):
        lines = ["# 当前中文源文摘录", "", "从当前已生成的 paragraphs/source-units manifests 原样提取 zh_critical；不含旧英文、例句或预写释义。", "", "默认每样本只给所属完整中文单位，正文标为【本轮正文】，其余是同一单位连续场景。相邻单位仅列定位，可按需查当前中文全文；这些定位不是新增必读范围。逐段hash及来源行留在source-paired.manifest.jsonl／source-comparison.json，不在阅读稿重复。", "", f"中文定本 SHA256：`{INPUTS['build/zh-critical.txt']['sha256']}`。", ""]
        for s in chosen:
            lines += [f"## {s['sample_id']} · {s['category']}", "", "正文：" + "、".join(f"`{p}`" for p in s["source_paragraph_ids"]) + "。", ""]
            unit = units[s["source_unit_id"]]
            neighbours = [ordinal_units[unit["ordinal"] + d] for d in (-1, 1) if unit["ordinal"] + d in ordinal_units]
            lines += ["相邻原文定位：" + "；".join(f"{u['source_unit_id']} · {u['heading_critical']}（source-units.jsonl:{u['_manifest_line']}）" for u in neighbours) + "。", ""]
            for delta in (0,):
                if unit["ordinal"] + delta not in ordinal_units:
                    continue
                u = ordinal_units[unit["ordinal"] + delta]
                uid = u["source_unit_id"]
                assert len(by_unit[uid]) == u['paragraph_count']
                lines += [f"### {uid} · {u['heading_critical']}", "", f"source-units.jsonl:{u['_manifest_line']}；完整 {u['paragraph_count']} 段。", ""]
                for p in by_unit[uid]:
                    label = "本轮正文" if p["paragraph_id"] in s["source_paragraph_ids"] else "场景上下文"
                    lines += [f"#### {p['paragraph_id']}【{label}】", "", p["zh_critical"], ""]
        return "\n".join(lines)
    read("build/zh-critical.txt")
    assert INPUTS["build/zh-critical.txt"]["sha256"] == "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
    write("source-paired.md", packet([s for s in samples if s["sample_id"] in {"PILOT-004", "PILOT-005", "PILOT-006"}]))
    write("source-other-four.md", packet([s for s in samples if s["sample_id"] not in {"PILOT-004", "PILOT-005", "PILOT-006"}]))
    paired_units = {s['source_unit_id'] for s in samples if s['sample_id'] in {'PILOT-004','PILOT-005','PILOT-006'}}
    write("source-paired.manifest.jsonl", "".join(json.dumps({"source_unit": units[uid], "paragraph": p}, ensure_ascii=False) + "\n" for uid in sorted(paired_units) for p in by_unit[uid]))
    style_path = "docs/editorial/translation-style-guide.md"
    style_lines = read(style_path).splitlines()
    # Exact excerpts only; sentence 60's historical canonical examples are omitted.
    common = ["# 共同风格原则摘录（非新冻结）", "", f"来源 `{style_path}`，SHA256 `{INPUTS[style_path]['sha256']}`。按主任务指定仅摘 S01–S14、R0–R3、句法／对白／命名／注释原则。", "", "摘录范围：原文件7–59、62–72行；省略60行旧命名示例整段、开头stale叙述及74行起全部旧试译示例。保留规则自身的边界词，不附旧译文或品味范例。本摘录不是M4已接受或本轮style-freeze。", ""]
    common += style_lines[6:59] + [""] + style_lines[61:72]
    write("common-style.md", "\n".join(common) + "\n")
    items = table("data/nomenclature/items.tsv")
    owners = {r["entity_id"]: r for r in table("data/termbase/entities.tsv")}
    owners.update({r["term_id"]: r for r in table("data/termbase/terms.tsv")})
    renderings = table("data/nomenclature/rendering-candidates.tsv")
    dossiers = table("data/nomenclature/dossiers.tsv")
    receipts = {r["receipt_id"]: r for r in table("data/governance/task-receipts.tsv")}
    paired_ids = {"PILOT-004": ["NOM-000005", "NOM-000406", "NOM-000093"], "PILOT-005": ["NOM-000005", "NOM-000760", "NOM-000761", "NOM-000116", "NOM-000034", "NOM-000221", "NOM-000448", "NOM-000014"], "PILOT-006": ["NOM-000005", "NOM-000027", "NOM-000385"]}
    cache = {}
    naming = ["# 004／005／006 当前 M3 原件定位", "", "本文件只索引当前正式 owner、approved rendering 及 accepted DOS 的准确P/C/A；不是凭同串给用法许可，也不是旧试译范例。这里只按已知实际命名对象定位，未声称穷尽场景全部普通词／潜在典故。完整条件与连续用法须沿所列item记录、actual_uses和有效继承附件读取；不得把旧selected历史当当前裁定。", "", "机械提取不新增文学判断；普通称呼、比拟和叙述不因字面与canonical相同就成为专名。", ""]
    records = []
    for sample_id, ids in paired_ids.items():
        naming += [f"## {sample_id}", "", "| item／owner | 中文 | 当前 owner 英文 | approved REND | 当前完整 P 定位 |", "| --- | --- | --- | --- | --- |"]
        for iid in ids:
            item = next(r for r in items if r["item_id"] == iid)
            owner = owners[item["canonical_owner_id"]]
            dos = [r for r in dossiers if r["item_id"] == iid and r["stage"] == "M3" and r["status"] == "accepted"]
            assert len(dos) == 1
            d = dos[0]
            path = d["dossier_path"]
            if path not in cache:
                cache[path] = js(path)
            pj = cache[path]
            idx, rec = next((i, r) for i, r in enumerate(pj["item_records"]) if r["item_id"] == iid)
            approved = [r for r in renderings if r["item_id"] == iid and r["status"] == "approved"]
            chain = {role: receipts[d[f"{role}_receipt_id"]] for role in ("producer", "review", "adjudication")}
            for rr in chain.values():
                read(rr["output_path"])
                assert INPUTS[rr["output_path"]]["sha256"] == rr["output_sha256"]
            locator = f"{path}#/item_records/{idx}"
            naming.append(f"| `{iid}`／`{item['canonical_owner_id']}` | {item['zh_form']} | {owner['en_preferred']} | {'; '.join(r['rendering_id'] + ': ' + r['english_form'] for r in approved)} | `{locator}` |")
            records.append({"sample_id": sample_id, "item": item, "owner": owner, "approved_renderings": approved, "accepted_dossier": d, "P_pointer": f"/item_records/{idx}", "P_path": path, "P_sha256": INPUTS[path]["sha256"], "chain_receipts": chain, "item_record_keys": list(rec), "current_selected_interface": {k: v for k,v in rec.items() if k not in {"exact_current_projection", "effective_inherited_literary_chain", "actual_uses"}}, "selection_and_promotion": {k: v for k,v in rec.get("exact_current_projection", {}).items() if k in {"selection", "promotion", "name_analysis"}}, "effective_inherited_literary_chain": rec.get("effective_inherited_literary_chain"), "actual_uses": rec.get("actual_uses"), "limits": pj.get("limits")})
        naming += [""]
    naming += ["## 可复核的完整记录与限制", "", "`paired-naming-locators.json`给上述每项原始DOS、owner、approved REND、三张准确收据、P JSON pointer、当前n2/n3/n4及明确原P后继、selection/promotion、effective_inherited_literary_chain、原样actual_uses和包级limits。该文件保留条件而不改写成英文例句；若actual_uses指向载荷，须按准确路径／source_key查看，不能把索引存在视为已经读完。当前提取只完成原件定位和锁核；尚未逐份展开actual_uses载荷。消费者可直接按正式P原件和其附件查证。", "", "特别注意：NOM-000221的owner是`Original Spirit`，approved REND是`original spirit`，两者不可自行判等或选一覆盖；须读当前P的selection、原P后继及其大小写条件。NOM-000761当前owner是TERM-1344／`sealing glyph`，不是旧TERM-0437的表值。", ""]
    write("naming-paired.md", "\n".join(naming))
    write_json("paired-naming-locators.json", records)
    # The common consumer bundle excludes historical controls and old English.
    bundle_names = ["source-paired.md", "source-paired.manifest.jsonl", "common-style.md", "naming-paired.md", "paired-naming-locators.json"]
    write_json("paired-input-locks.json", {"identity": "/root/m3_final_delivery_verification_sol", "scope": "PILOT-004/005/006 shared current Chinese/style/current-M3 locators; no TP-only materials; locator extraction is not complete reading of every use payload", "files": [{"path": str((OUT / n).relative_to(ROOT)).replace('\\','/'), "sha256": sha((OUT/n).read_bytes()), "bytes": (OUT/n).stat().st_size} for n in bundle_names], "source_dependencies": [v for k,v in sorted(INPUTS.items()) if k != old_path and k != declaration_path]})
    write_json("input-locks.json", {"identity": "/root/m3_final_delivery_verification_sol", "inputs": list(INPUTS.values())})
    print(json.dumps({"samples": len(samples), "paragraphs": sum(len(s["source_paragraph_ids"]) for s in samples), "same_unit_hashes": sum(c["same_unit_hash"] for c in comparisons), "paired_bundle": [{"name": n, "sha256": sha((OUT/n).read_bytes()), "bytes": (OUT/n).stat().st_size} for n in bundle_names + ["paired-input-locks.json"]]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
