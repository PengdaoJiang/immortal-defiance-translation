#!/usr/bin/env python3
"""Build a traceable candidate map for this job's 94 active realm items.

This is an indexer only. Literal hits are candidates, never editorially read or
accepted uses. It writes only beside this script.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
ITEMS = ROOT / "data/nomenclature/items.tsv"
FORMS = ROOT / "data/nomenclature/forms.tsv"
DISPOSITIONS = ROOT / "build/cli-construction/root-m2-project-pca-receipted-20261004-t/nomenclature/input-dispositions.json"
ORIGINS = ROOT / "build/cli-construction/root-m2-project-pca-receipted-20261004-t/nomenclature/chinese-origins.tsv"
PARAGRAPHS = ROOT / "build/manifests/paragraphs.jsonl"
UNITS = ROOT / "build/manifests/source-units.jsonl"
PARATEXT = ROOT / "build/manifests/paratext.jsonl"
VOLUMES = ROOT / "build/manifests/volumes.jsonl"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest().upper()


def tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def jsonl(path: Path):
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def dump_jsonl(path: Path, rows) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


items = [x for x in tsv(ITEMS) if x["research_status"] != "deprecated" and x["kind"] == "realm"]
item_by_id = {x["item_id"]: x for x in items}
assert len(items) == 94, f"Expected exactly 94 active realm items, got {len(items)}"

form_rows = [x for x in tsv(FORMS) if x["item_id"] in item_by_id]
surface_owners: dict[str, set[str]] = defaultdict(set)
surface_relations: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
for item in items:
    surface_owners[item["zh_form"]].add(item["item_id"])
    surface_relations[(item["item_id"], item["zh_form"])].append({"relation_type": "canonical", "form_id": "", "context_anchor": item["context_anchor"]})
for form in form_rows:
    surface_owners[form["zh_form"]].add(form["item_id"])
    surface_relations[(form["item_id"], form["zh_form"])].append({"relation_type": form["relation_type"], "form_id": form["form_id"], "context_anchor": form["context_anchor"]})

disp = json.loads(DISPOSITIONS.read_text(encoding="utf-8"))
disp_by_item: dict[str, list[dict]] = defaultdict(list)
for group in disp["dispositions"]:
    for item_id in group.get("item_ids", []):
        if item_id in item_by_id:
            disp_by_item[item_id].append(group)

origin_rows = tsv(ORIGINS)
origin_by_id = {x.get("claim_id"): x for x in origin_rows if x.get("claim_id")}

scope_rows = []
claim_rows = []
for item in items:
    groups = disp_by_item.get(item["item_id"], [])
    assert len(groups) == 1, f"Expected one current M2 disposition for {item['item_id']}, got {len(groups)}"
    g = groups[0]
    claim_ids = g.get("required_claim_ids", [])
    for claim_id in claim_ids:
        origin = origin_by_id.get(claim_id)
        claim_rows.append({
            "item_id": item["item_id"],
            "group_id": g["group_id"],
            "claim_id": claim_id,
            "claim_record": origin,
            "disposition_mode": g.get("mode"),
            "item_rationale": g.get("rationale"),
            "in_book_interpretation": g.get("in_book_interpretation"),
            "limits": g.get("limits"),
        })
    scope_rows.append({
        "item_id": item["item_id"],
        "kind": item["kind"],
        "research_status": item["research_status"],
        "zh_form": item["zh_form"],
        "first_source_unit": item["first_source_unit"],
        "context_anchor": item["context_anchor"],
        "canonical_owner_id": item["canonical_owner_id"],
        "source_status": item["source_status"],
        "notes": item["notes"],
        "m2_group_id": g["group_id"],
        "m2_mode": g.get("mode"),
        "required_claim_ids": claim_ids,
        "m2_rationale": g.get("rationale"),
        "m2_in_book_interpretation": g.get("in_book_interpretation"),
        "m2_limits": g.get("limits"),
        "m2_evidence": g.get("evidence", []),
    })

dump_jsonl(JOB / "scope-items.jsonl", scope_rows)
dump_jsonl(JOB / "selected-m2-claims.jsonl", claim_rows)

units = {x["source_unit_id"]: x for x in jsonl(UNITS)}
volumes = {x["volume_id"]: x for x in jsonl(VOLUMES)}
surfaces = sorted(surface_owners, key=lambda s: (-len(s), s))
alternation = re.compile("|".join(re.escape(s) for s in surfaces))
hits = []
counts_by_item = Counter()
paragraph_count = 0

def add_text_hits(text: str, *, location: str, source_anchor: str, source_unit_id: str = "", paragraph_id: str = "", ordinal=None, metadata=None):
    nonlocal_placeholder = None
    local = []
    # Alternation is longest-first. Accepted spans don't nest a shorter active
    # label inside a longer registered compound.
    for m in alternation.finditer(text):
        surface = m.group(0)
        owners = sorted(surface_owners[surface])
        relation_records = []
        for owner in owners:
            relation_records.extend(surface_relations[(owner, surface)])
            counts_by_item[owner] += 1
        local.append({
            "location": location,
            "source_anchor": source_anchor,
            "source_unit_id": source_unit_id,
            "paragraph_id": paragraph_id,
            "ordinal": ordinal,
            "span_start": m.start(),
            "span_end": m.end(),
            "surface": surface,
            "candidate_item_ids": owners,
            "registered_relation": relation_records,
            "context": text,
            "metadata": metadata or {},
            "reader_status": "candidate-unread; literal scan only",
        })
    return local

for paragraph in jsonl(PARAGRAPHS):
    rows = add_text_hits(
        paragraph["zh_critical"], location="paragraph",
        source_anchor=paragraph["paragraph_id"],
        source_unit_id=paragraph["source_unit_id"],
        paragraph_id=paragraph["paragraph_id"], ordinal=paragraph["ordinal"],
        metadata={"source_line": paragraph.get("source_line")},
    )
    if rows:
        paragraph_count += 1
        unit = units.get(paragraph["source_unit_id"], {})
        volume = volumes.get(unit.get("volume_id"), {})
        for row in rows:
            row["metadata"].update({
                "critical_sha256": paragraph.get("critical_sha256"),
                "volume_id": unit.get("volume_id"),
                "volume_number": unit.get("volume_number"),
                "volume_title_zh": volume.get("title_zh"),
                "chapter_title_zh": unit.get("title_zh"),
                "chapter_heading_critical": unit.get("heading_critical"),
            })
        hits.extend(rows)

for unit in units.values():
    heading = unit.get("heading_critical", "")
    if heading:
        hits.extend(add_text_hits(
            heading, location="source-unit-heading", source_anchor=unit["source_unit_id"] + "#heading",
            source_unit_id=unit["source_unit_id"], metadata={
                "volume_id": unit.get("volume_id"), "volume_number": unit.get("volume_number"),
                "chapter_title_zh": unit.get("title_zh"),
            },
        ))
for record in jsonl(PARATEXT):
    text = record.get("zh_critical") or record.get("text_critical") or record.get("title_zh") or ""
    if text:
        anchor = record.get("anchor") or record.get("id") or record.get("paratext_id") or "paratext:unanchored"
        hits.extend(add_text_hits(text, location="paratext", source_anchor=anchor, metadata=record))
for record in jsonl(VOLUMES):
    text = record.get("title_zh", "")
    if text:
        anchor = record.get("volume_id", "") + "#volume-title"
        hits.extend(add_text_hits(text, location="volume-title", source_anchor=anchor, metadata=record))

dump_jsonl(JOB / "n4-usage-map.jsonl", hits)

anchors = {x["context_anchor"] for x in items if x.get("context_anchor")}
anchor_hits = [x for x in hits if x["source_anchor"] in anchors]
dump_jsonl(JOB / "anchor-context-candidates.jsonl", anchor_hits)

paragraph_by_id = {x["paragraph_id"]: x for x in jsonl(PARAGRAPHS)}
anchor_reading = []
for item in items:
    anchor = item["context_anchor"]
    if "#heading" in anchor:
        unit_id = anchor.split("#", 1)[0]
        unit = units.get(unit_id, {})
        following = [p for p in paragraph_by_id.values() if p["source_unit_id"] == unit_id]
        first_para = min(following, key=lambda p: p["ordinal"]) if following else None
        context = {
            "heading_critical": unit.get("heading_critical"),
            "first_paragraph_id": first_para.get("paragraph_id") if first_para else None,
            "first_paragraph_critical": first_para.get("zh_critical") if first_para else None,
        }
    else:
        p = paragraph_by_id.get(anchor)
        context = {
            "paragraph_id": p.get("paragraph_id") if p else None,
            "source_unit_id": p.get("source_unit_id") if p else None,
            "ordinal": p.get("ordinal") if p else None,
            "zh_critical": p.get("zh_critical") if p else None,
        }
    anchor_reading.append({
        "item_id": item["item_id"], "zh_form": item["zh_form"], "context_anchor": anchor,
        "first_source_unit": item["first_source_unit"], "item_notes": item["notes"],
        "anchored_context": context, "surface_found_in_anchor": item["zh_form"] in json.dumps(context, ensure_ascii=False),
        "reader_status": "pending actual reading",
    })
dump_jsonl(JOB / "anchor-reading.jsonl", anchor_reading)

hashes = {str(p.relative_to(ROOT)).replace("\\", "/"): sha(p) for p in [ITEMS, FORMS, DISPOSITIONS, ORIGINS, PARAGRAPHS, UNITS, PARATEXT, VOLUMES]}
(JOB / "input-locks.json").write_text(json.dumps({
    "schema_version": 1,
    "purpose": "M3-N2N4-0079 local N4 candidate map inputs",
    "critical_text_hash_expected": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
    "hashes_sha256": hashes,
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

summary = {
    "scope_item_count": len(items),
    "registered_surface_count": len(surface_owners),
    "paragraphs_with_literal_candidates": paragraph_count,
    "total_literal_candidates_including_metadata": len(hits),
    "candidate_hits_by_item": {x["item_id"]: counts_by_item[x["item_id"]] for x in items},
    "selected_claim_count": len(claim_rows),
    "selected_claims_missing_origin_record": sum(1 for x in claim_rows if x["claim_record"] is None),
    "anchor_context_candidate_count": len(anchor_hits),
    "all_hits_unread_by_indexer": True,
}
(JOB / "candidate-map-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
