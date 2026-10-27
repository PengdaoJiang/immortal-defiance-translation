import json
import sys
from pathlib import Path

ROOT = Path(r".")
ids = set(sys.argv[1:])
rows = []
with (ROOT / "build" / "manifests" / "paragraphs.jsonl").open(encoding="utf-8") as f:
    for line in f:
        row = json.loads(line)
        if row["paragraph_id"] in ids:
            rows.append(row)
for row in rows:
    print(row["paragraph_id"], row["zh_critical"])
