#!/usr/bin/env python3
"""Run the standard M2 validator against only this explicitly scoped L115 slice."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
PIPELINE_SHA = "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294"
pipeline_path = ROOT / "scripts/novel_pipeline.py"
if hashlib.sha256(pipeline_path.read_bytes()).hexdigest().upper() != PIPELINE_SHA:
    raise RuntimeError("authorized standard pipeline lock changed")
import novel_pipeline as pipeline  # noqa: E402

MAP_REL = "data/nomenclature/discovery/r1-20261004-literary-tp115.attachment-map.json"
MAP_SHA = "34CB53AB990F9FF7D825F2B79561C8A7114185CC880B62FAB195F44E39FB8536"
ITEMS_REL = "build/staging/m2-external-20261004-current-candidate/nomenclature/items.tsv"
ITEMS_SHA = "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF"
CRITICAL_SHA = "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00"
DOC_PATH = HERE / "payload/input-dispositions.fragment.json"
CLAIMS_PATH = HERE / "payload/chinese-origins.tsv"
SOURCES_PATH = HERE / "payload/sources.tsv"
REPORT_PATH = HERE / "validation-report.json"


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def read_tsv(path: Path) -> list[dict[str, str]]:
    import csv

    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def main() -> dict[str, object]:
    map_path = ROOT / MAP_REL
    items_path = ROOT / ITEMS_REL
    if sha_file(map_path) != MAP_SHA or sha_file(items_path) != ITEMS_SHA:
        raise ValueError("locked map or current candidate items changed")
    map_obj = json.loads(map_path.read_text(encoding="utf-8"))
    document = json.loads(DOC_PATH.read_text(encoding="utf-8"))
    ids = [str(row["id"]) for row in map_obj["inputs"]]
    if len(ids) != 115 or len(set(ids)) != 115:
        raise ValueError("the local map is not exactly 115 unique inputs")
    wanted_keys = {f"item:{item_id}" if item_id.startswith("NOM-") else item_id for item_id in ids}

    all_owners = {row["item_id"]: row for row in read_tsv(items_path)}
    full_census = pipeline.m2_external_input_census(all_owners)
    if not wanted_keys <= set(full_census):
        raise ValueError(f"standard M2 census lacks local inputs: {sorted(wanted_keys - set(full_census))[:8]}")
    local_census = {key: full_census[key] for key in wanted_keys}
    targets = {item_id for group in document["dispositions"] for item_id in group["item_ids"]}
    if not targets <= set(all_owners):
        raise ValueError(f"current candidate owners missing: {sorted(targets - set(all_owners))[:8]}")
    local_owners = {item_id: all_owners[item_id] for item_id in targets}

    # Keep all claims and all registered names visible to the standard
    # projection; only the input census and current item-owner map are scoped.
    names = read_tsv(ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature/name-analysis.tsv")
    tables = {
        "chinese-origins": read_tsv(CLAIMS_PATH),
        "name-analysis": names,
    }

    paragraph_rows = [
        json.loads(line)
        for line in (ROOT / "build/manifests/paragraphs.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    context_anchors = {
        row["paragraph_id"]: row["zh_critical"]
        for row in paragraph_rows
        if row.get("paragraph_id") and row.get("zh_critical") is not None
    }
    corpus = pipeline._current_corpus_for_assembly()[4]
    context_anchors.update({f"{volume.volume_id}#heading": volume.heading_critical for volume in corpus.volumes})
    context_anchors.update({f"{unit.source_unit_id}#heading": unit.heading_critical for unit in corpus.units})

    # The standard validator remains unchanged. Its only local scope inputs are
    # the filtered canonical census and the matching current NOM owners.
    original_census = pipeline.m2_external_input_census
    try:
        pipeline.m2_external_input_census = lambda _owners: local_census
        report = pipeline.validate_m2_external_screening(
            {
                "source_critical_sha256": CRITICAL_SHA,
                "screening_evidence": {
                    "path": DOC_PATH.relative_to(ROOT).as_posix(),
                    "sha256": sha_file(DOC_PATH),
                },
            },
            CRITICAL_SHA,
            item_owners=local_owners,
            tables=tables,
            context_anchors=context_anchors,
            research_sources_path=SOURCES_PATH,
            receipts={"by_id": {}},
        )
    finally:
        pipeline.m2_external_input_census = original_census

    result = {
        "pipeline_sha256": PIPELINE_SHA,
        "scope": "localized 115 inputs; full M2 pool not represented",
        "input_count": len(local_census),
        "owner_count": len(local_owners),
        "group_count": len(document["dispositions"]),
        "valid": report["valid"],
        "complete_for_local_scope": report["complete"],
        "disposed_inputs": report["disposed_inputs"],
        "external_required_inputs": report["external_required_inputs"],
        "external_satisfied_inputs": report["external_satisfied_inputs"],
        "covered_item_count": len(report["covered_item_ids"]),
        "inherited_group_count": len(report["inherited_group_ids"]),
        "errors": report["errors"],
        "full_pool_complete": False,
        "formal_assembly_or_acceptance": False,
    }
    REPORT_PATH.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not report["valid"] or not report["complete"] or report["disposed_inputs"] != 115:
        raise SystemExit(1)
    return result


if __name__ == "__main__":
    main()
