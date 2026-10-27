#!/usr/bin/env python3
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
LEDGER = ROOT / "data/nomenclature/discovery/m2-repair-20260828-literary-morphology-ledger.jsonl"
BATCHES = ROOT / "build/staging/m2-repair-20260828-candidate/nomenclature/batches"

def clean(text: str) -> str:
    replacements = {"artifact":"器物","ability":"能力","technique":"术法","poetic-compound":"诗性复合表达","realm":"修炼境界","organization":"组织","place":"地点","cultural-concept":"文化概念","species":"物种","material":"材料","measure":"量度","title":"称号","nickname":"绰号","alias":"别名","formation":"阵法","institution":"制度","person-name":"人物姓名","other":"其他称名","meaning-name":"寓意性称名","han-surname-given":"汉式姓名称名"}
    for old,new in replacements.items(): text=re.sub(rf"(?<![A-Za-z0-9-]){old}(?![A-Za-z0-9-])",new,text)
    for old,new in {"精确证据为":"正文证据见","边界控制":"义界","已锁定小说义":"小说义","全文核对义界":"正文义界"}.items(): text=text.replace(old,new)
    text=re.sub(r"本书把(.+?)用于类别(.+?)([。；])",r"\1在正文中指\2\3",text)
    text=text.replace("本书把", "正文以")
    text=text.replace("本项义界", "本项在正文中的所指").replace("全书同形复核把真实语义首锚", "正文语义首锚")
    text=text.replace("中文构形回读批次", "中文构形回读").replace("批次", "")
    return text.replace("。。","。").replace("；；","；").replace("！。","！").replace("？。","？")

records={}
for path in BATCHES.glob("M2-N1-*.m2-repair-20260828.producer.json"):
    for row in json.loads(path.read_text(encoding="utf-8"))["item_records"]: records[row["item_id"]]=row
originals={}
for path in (ROOT / "data/nomenclature/batches").glob("M2-N1-*.producer.json"):
    if ".m2-repair-" in path.name: continue
    payload=json.loads(path.read_text(encoding="utf-8"))
    for row in payload.get("item_records",[]): originals[row["item_id"]]=row
out=[]
for line in LEDGER.read_text(encoding="utf-8").splitlines():
    row=json.loads(line); rec=records.get(row["item_id"])
    row["morphology"]=clean(row["morphology"]); row["literary_rationale"]=clean(row["literary_rationale"])
    proposed=clean(rec["novel_sense"] if rec else row["governed_context_summary"])
    if re.search(r"中的‘.*?’指向本句所写的.*?锚句为", proposed) and row["item_id"] in originals:
        proposed=clean(originals[row["item_id"]].get("novel_sense", proposed))
    row["governed_context_summary"]=proposed
    row["anchor_excerpt"]=clean(row["anchor_excerpt"])
    for key in ("morphology","literary_rationale","governed_context_summary","anchor_excerpt"):
        row[key]=re.sub(r"((?:PT|SU)-\d{6})-该处第(\d{4})段",r"\1-P\2",row[key])
        row[key]=re.sub(r"(?<![A-Za-z0-9-])(item|critical)(?![A-Za-z0-9-])",lambda m:{"item":"称名项","critical":"中文校勘本"}[m.group()],row[key])
    out.append(json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(",",":")))
LEDGER.write_text("\n".join(out)+"\n",encoding="utf-8",newline="\n")
