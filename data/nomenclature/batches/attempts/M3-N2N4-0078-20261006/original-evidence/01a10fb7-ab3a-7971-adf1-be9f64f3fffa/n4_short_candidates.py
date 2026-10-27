import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(r".")
JOB = ROOT / "build" / "cli-construction" / "m3-first-production-20261006-a" / "job-04"
TERMS = ["司徒", "南宫", "欧阳道友", "上官老弟", "司马道友", "司马老儿", "司马掌门", "慕容兄", "慕容道友", "八极魔君", "黑衣魔君", "司马"]
paragraphs = ROOT / "build" / "manifests" / "paragraphs.jsonl"
rows = []
counts = Counter()
with paragraphs.open(encoding="utf-8") as src:
    for line in src:
        obj = json.loads(line)
        text = obj["zh_critical"]
        for term in TERMS:
            start = 0
            while True:
                pos = text.find(term, start)
                if pos < 0:
                    break
                # Compound-surname-only candidates exclude the same text when
                # it is merely the initial substring of a full canonical name.
                if term in ("司徒", "南宫"):
                    if text[pos:pos+3] == ("司徒南" if term == "司徒" else "南宫寒"):
                        start = pos + 1
                        continue
                if term == "司马" and any(text.startswith(name, pos) for name in ("司马如风", "司马云", "司马云南", "司马墨", "司马道友", "司马老儿", "司马掌门")):
                    start = pos + 1
                    continue
                rows.append({"term": term, "paragraph_id": obj["paragraph_id"], "source_unit_id": obj["source_unit_id"], "offset": pos, "zh_critical": text})
                counts[term] += 1
                start = pos + 1
with (JOB / "shortform-candidates.jsonl").open("w", encoding="utf-8", newline="\n") as out:
    for row in rows:
        out.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
only = sys.argv[1] if len(sys.argv) > 1 else None
begin = int(sys.argv[2]) if len(sys.argv) > 2 else 0
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 1000000
for term in TERMS:
    selected = [r for r in rows if r["term"] == term]
    print("TERM", term, "matches", counts[term], "paragraphs", len({r['paragraph_id'] for r in selected}))
    if only and only != term:
        continue
    for row in selected[begin:begin+limit]:
        print(row["paragraph_id"], "@", row["offset"], row["zh_critical"])
