import csv
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]
forms = list(csv.DictReader((JOB / "selected-realm-forms.tsv").open(encoding="utf-8-sig", newline=""), delimiter="\t"))
anchors = {row["context_anchor"] for row in forms}
paragraph_ids = {anchor for anchor in anchors if "#heading" not in anchor}
unit_ids = {anchor.split("#", 1)[0] for anchor in anchors if "#heading" in anchor}

paragraphs = {}
with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8") as stream:
    for line in stream:
        row = json.loads(line)
        if row["paragraph_id"] in paragraph_ids:
            paragraphs[row["paragraph_id"]] = row

units = {}
with (ROOT / "build/manifests/source-units.jsonl").open(encoding="utf-8") as stream:
    for line in stream:
        row = json.loads(line)
        if row["source_unit_id"] in unit_ids:
            units[row["source_unit_id"]] = row

missing = sorted(paragraph_ids - paragraphs.keys()) + sorted(unit_ids - units.keys())
if missing:
    raise SystemExit(f"missing selected form anchors: {missing}")

records = []
for form in forms:
    anchor = form["context_anchor"]
    if anchor.endswith("#heading"):
        unit = units[anchor.split("#", 1)[0]]
        records.append({
            "kind": "heading", "anchor": anchor, "form_id": form["form_id"],
            "item_id": form["item_id"], "zh_form": form["zh_form"],
            "relation_type": form["relation_type"], "title_critical": unit["heading_critical"],
        })
    else:
        paragraph = paragraphs[anchor]
        records.append({
            "kind": "paragraph", "anchor": anchor, "paragraph_id": paragraph["paragraph_id"],
            "form_id": form["form_id"], "item_id": form["item_id"],
            "zh_form": form["zh_form"], "relation_type": form["relation_type"],
            "zh_critical": paragraph["zh_critical"],
        })

with (JOB / "selected-realm-form-contexts.jsonl").open("w", encoding="utf-8", newline="") as stream:
    for record in records:
        stream.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")

print(json.dumps({
    "forms": len(forms), "unique_anchors": len(anchors),
    "paragraphs_read": len(paragraphs), "headings_read": len(units),
    "missing": missing, "context_anchors": sorted(anchors),
}, ensure_ascii=False, indent=2))
