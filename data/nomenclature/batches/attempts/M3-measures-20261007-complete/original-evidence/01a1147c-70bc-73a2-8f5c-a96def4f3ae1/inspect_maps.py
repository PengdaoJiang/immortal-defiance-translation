"""Read-only display of exact inherited English routes, deduplicated by equality.

No classification, acceptance or corpus transformation is performed.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(r".")
LOCKS = json.loads(pathlib.Path("inputs/input-locks.json").read_text("utf-8"))
label, start, stop = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
source = next(x for x in LOCKS if x.get("label") == label and x["path"].endswith("use-map.jsonl"))
rows = [json.loads(s) for s in (ROOT / source["path"]).read_text("utf-8-sig").splitlines()]
groups = {}
for line, row in enumerate(rows, 1):
    for target in row.get("targets", [row]):
        route = target.get("projection", target.get("english_route", ""))
        key = (target.get("target", target.get("object_id")), route)
        groups.setdefault(key, []).append((line, row.get("paragraph_id", row.get("anchor")), target))
for i, ((item, route), members) in enumerate(groups.items()):
    if start <= i < stop:
        print(f"{i} {members[0][1]} {item}: {route}")
print("TOTAL exact unique item/route groups", len(groups), "; shown", start, min(stop, len(groups)))
