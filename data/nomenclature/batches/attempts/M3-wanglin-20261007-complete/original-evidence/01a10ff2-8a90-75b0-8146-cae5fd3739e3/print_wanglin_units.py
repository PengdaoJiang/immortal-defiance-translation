#!/usr/bin/env python3
"""Print full target paragraphs plus one neighboring paragraph per side."""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path


JOB = Path(__file__).resolve().parent
REPO = JOB.parents[3]
MAP = JOB / "wanglin-use-map.jsonl"
PARAGRAPHS = REPO / "build/manifests/paragraphs.jsonl"


def main() -> None:
    if len(sys.argv) not in (3, 5):
        raise SystemExit(
            "usage: py -3 print_wanglin_units.py FIRST_ORDINAL LAST_ORDINAL "
            "[FIRST_PARAGRAPH_ORDINAL LAST_PARAGRAPH_ORDINAL]"
        )
    first, last = map(int, sys.argv[1:3])
    paragraph_range = tuple(map(int, sys.argv[3:5])) if len(sys.argv) == 5 else None
    targets: dict[str, dict[int, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for line in MAP.open(encoding="utf-8"):
        row = json.loads(line)
        if (row["source_kind"] == "critical-paragraph"
                and row["read_state"] == "unread"
                and first <= row["source_metadata"]["source_unit_ordinal"] <= last):
            if paragraph_range is not None:
                paragraph_ordinal = int(row["paragraph_id"].rsplit("-P", 1)[1])
                if not paragraph_range[0] <= paragraph_ordinal <= paragraph_range[1]:
                    continue
            targets[row["source_unit_id"]][row["source_metadata"]["source_unit_ordinal"]].append(row)

    selected: dict[str, list[dict]] = defaultdict(list)
    for line in PARAGRAPHS.open(encoding="utf-8"):
        row = json.loads(line)
        unit = row["source_unit_id"]
        if unit in targets:
            selected[unit].append(row)

    for ordinal in range(first, last + 1):
        unit = f"SU-{ordinal:06d}"
        if unit not in targets:
            print(f"## {unit}: no unread target mapping")
            continue
        paragraphs = selected[unit]
        by_id = {row["paragraph_id"]: row for row in paragraphs}
        unit_hits = targets[unit][ordinal]
        target_ids = {row["paragraph_id"] for row in unit_hits}
        target_ordinals = {r["ordinal"] for r in paragraphs if r["paragraph_id"] in target_ids}
        chosen = set(target_ordinals)
        for number in target_ordinals:
            if number > 1:
                chosen.add(number - 1)
            chosen.add(number + 1)
        print(f"## {unit} | {len(target_ordinals)} target paragraphs")
        for paragraph in paragraphs:
            number = paragraph["ordinal"]
            if number not in chosen:
                continue
            hits = [row for row in unit_hits if row["paragraph_id"] == paragraph["paragraph_id"]]
            # A target paragraph can have multiple candidate spans; show exact local strings.
            surfaces = []
            for hit in hits:
                start, end = hit["span_0_based"]
                text = paragraph["zh_critical"]
                surfaces.append(f"{hit['surface']}[{start}:{end}]={text[start:end]}")
            role = "TARGET " + ", ".join(surfaces) if surfaces else "CONTEXT"
            print(f"[{paragraph['paragraph_id']}] {role}\n{paragraph['zh_critical']}")


if __name__ == "__main__":
    main()
