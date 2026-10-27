"""Reproduce only this producer's scoped preparation; never install or allocate IDs."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
TASK = "/root/m3_p_culture_techniques"
FB = "build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build"
BASE = FB + "/candidate-combination"
EY = "build/cli-construction/m3-four-owner-representation-preparations-20261011-ey/job-03/build"
FG = "build/cli-construction/m3-three-chinese-reading-preparations-20261011-fg/job-01/build"
FN1 = "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-01/build"
FN2 = "build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-02/build"
FD = "build/cli-construction/m3-owner-combination-independent-verification-20261011-fd/job-01/independent-verification.md"
FS2 = "build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-02/build/fn02-verification"
OTHER_P = "build/cli-construction/m3-final-natural-producers-20261007-bp/job-02"
OTHER_C = "build/cli-construction/m3-ready-counters-species-local-20261007-by/job-01"
OTHER_A = "data/nomenclature/batches/attempts/M3-other-20261007-complete/adjudication.md"
OTHER_LOCAL_A = "data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md"
ALL_A = "data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final"
SNAPSHOT = "data/editorial/m2-chinese-nomenclature-snapshot.json"
SNAPSHOT_HASH = "423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53"
ZH_HASH = "9D29250026697D6A70FAA04C7E468490841B2E78A156FCAACAB6E89C8222B9EC"
CRITICAL = "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
GROUPS = {"ALLUSIONS": 174, "CULTURE": 206, "OTHER": 129, "TECHNIQUES": 445}
MAIN_PINYIN = "qian jin san qu huan fu lai"
ALT_PINYIN = "qian jin san qu hai fu lai"
EN_AFTER = {
    "NOM-001765": "fragments of Tusi's consciousness",
    "NOM-002662": "spirit of the Mystic Yin Cauldron",
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def canonical(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def record_hash(value) -> str:
    return digest(canonical(value).encode("utf-8"))


def read_json(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def tsv(path: str):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def jsonl(path: str):
    with (ROOT / path).open(encoding="utf-8-sig") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def file_record(path: str):
    data = (ROOT / path).read_bytes()
    return {"path": path, "sha256": digest(data), "bytes": len(data)}


def bytes_json(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def bytes_jsonl(values) -> bytes:
    return ("".join(canonical(value) + "\n" for value in values)).encode("utf-8")


def put(name: str, data: bytes):
    target = OUT / name
    assert target.parent == OUT
    if target.exists():
        assert target.read_bytes() == data, f"Frozen preparation differs: {name}"
    else:
        with target.open("xb") as handle:
            handle.write(data)


def main():
    paths = [
        "AGENTS.md", "data/governance/schema.md", "data/nomenclature/schema.md",
        SNAPSHOT, "data/nomenclature/items.tsv", "build/manifests/paragraphs.jsonl",
        FB + "/handoff.md", FB + "/reconciliation-report.md", FB + "/output-locks.json",
        BASE + "/output-locks.json", BASE + "/termbase/terms.tsv",
        BASE + "/nomenclature/english-main-selections.tsv",
        BASE + "/nomenclature/rendering-candidates.tsv", FD,
        FG + "/reading-notes.md", FG + "/pinyin-field-delta.tsv",
        FG + "/input-locks.json", FG + "/output-locks.json",
        FN1 + "/output-locks.json", FN2 + "/correspondence.md",
        FN2 + "/localized-after-delta.jsonl", FN2 + "/input-output-locks.json",
        FS2 + "/REPORT.md", FS2 + "/locks.json",
        OTHER_P + "/literary.md", OTHER_P + "/usage.md",
        OTHER_C + "/item-review.md", OTHER_C + "/usage-review.md",
        OTHER_A, OTHER_LOCAL_A,
        ALL_A + "/item-adjudication.md", ALL_A + "/usage-adjudication.md",
        ALL_A + "/group-adjudication.md", ALL_A + "/adjudication.md",
    ]
    paths += [EY + "/" + name for name in (
        "handoff.md", "output-locks.json", "input-locks.json", "source-file-locks.json",
        "other-local-owner-drafts.tsv", "existing-term-field-drafts.tsv",
        "existing-term-field-deltas.tsv", "representation-dossiers.md",
        "item-source-locks.jsonl", "scoped-evidence.jsonl", "supplemental-context.json",
        "category-decisions.txt", "pinyin-other.txt", "pinyin-terms.txt",
        "holds.tsv", "boundary-guards.json",
    )]
    members = {}
    scope = []
    for group, count in GROUPS.items():
        path = FN1 + f"/candidate-root/packages/M3-N2N4-20261011-{group}/members.jsonl"
        paths.append(path)
        rows = jsonl(path)
        assert len(rows) == count
        for index, row in enumerate(rows, 1):
            item = row["item_id"]
            assert item not in members
            members[item] = row
            scope.append({
                "item_id": item, "group": group.lower(),
                "member_input": {"path": path, "line_1_based": index,
                                 "canonical_record_sha256": record_hash(row)},
                "p_reference_retained": row["p_source_reference"],
                "a_references_retained": row["effective_a_references"],
                "local_overlay_retained": row["fb_local_overlay_projection"],
                "existing_rendering_id": row["fb_current_main_selection_surface"]["rendering_id"],
                "existing_standard_owner_id": row["owner_assignment_from_fb_current_surface"]["standard_owner_id"],
                "actual_use_record_count_for_navigation_only": len(row["aggregate_actual_use_records"]),
                "disposition": "inherit effective locked conclusions and actual-use limits; not a new whole-item adjudication",
                "preparation_exception": (
                    "local-before-after.jsonl" if item in {*EN_AFTER, "NOM-003284"}
                    else "interface-dispositions.json" if item == "NOM-001362" else ""
                ),
                "final_candidate_confirmed": False,
            })
    assert len(members) == 954

    inputs = [file_record(path) for path in sorted(set(paths))]
    hashes = {value["path"]: value["sha256"] for value in inputs}
    assert hashes[SNAPSHOT] == SNAPSHOT_HASH
    assert hashes[BASE + "/output-locks.json"] == "4AB385BBCB54784765B29C4C00BE39F5D84D14A5943E124630372B3DCA6175CB"
    assert hashes[EY + "/output-locks.json"] == "FDF560E088121B0C7E11B17685A92E1A39D630C81440E0CE967EA2161FF5B16E"
    assert hashes[FD] == "C46F3BACA4570845DE66ECC2C6C19CD71F66ED5C6EF793D0B17B8BA4FDBCB747"
    assert hashes[FN2 + "/localized-after-delta.jsonl"] == "80BA2F5B1C0A8DA42EC818F455C7E737412F81360965E8B2563277AF36AB32D5"
    snapshot = read_json(SNAPSHOT)
    assert snapshot["chinese_projection_sha256"] == ZH_HASH
    assert snapshot["source_critical_sha256"] == CRITICAL
    current = {row["item_id"]: row for row in tsv("data/nomenclature/items.tsv")}
    terms = {row["term_id"]: row for row in tsv(BASE + "/termbase/terms.tsv")}
    selections = {row["item_id"]: row for row in tsv(BASE + "/nomenclature/english-main-selections.tsv")}
    renders = {row["rendering_id"]: row for row in tsv(BASE + "/nomenclature/rendering-candidates.tsv")}
    ey_terms = tsv(EY + "/existing-term-field-drafts.tsv")
    ey_local = tsv(EY + "/other-local-owner-drafts.tsv")
    assert len(ey_terms) == 521 and len(ey_local) == 85
    assert [row["term_id"] for row in ey_terms] == [f"TERM-{n:04}" for n in range(789, 1310)]
    assert sum(not row["category_before"] for row in ey_terms) == 132
    assert sum(bool(row["pinyin_after_draft"]) for row in ey_terms) == 520
    confirmations = []
    for source_name, rows in (("existing-term-field-drafts.tsv", ey_terms), ("other-local-owner-drafts.tsv", ey_local)):
        for index, row in enumerate(rows, 2):
            item = row["item_id"]
            assert item in members
            official = current[item]
            for field, source in (("zh_form", "zh"), ("kind", "kind_unchanged"),
                                  ("context_anchor", "context_anchor"), ("first_source_unit", "first_source_unit")):
                assert official[field] == row[source], (item, field)
            term_id = selections[item]["standard_owner_id"]
            term = terms[term_id]
            is_existing = source_name == "existing-term-field-drafts.tsv"
            pinyin = row["pinyin_after_draft"] if is_existing else row["pinyin_draft"]
            category = row["category_after_draft"] if is_existing else row["category_draft"]
            if is_existing:
                assert row["term_id"] == term_id
            else:
                assert row["owner_table_draft"] == "terms" and category == "other"
            assert term["pinyin"] == pinyin and term["category"] == category
            assert term["zh"] == row["zh"]
            before = {field: term[field] for field in ("zh", "pinyin", "category", "en_preferred", "first_source_unit")}
            after = dict(before)
            if item == "NOM-003284":
                after["pinyin"] = MAIN_PINYIN
            if item in EN_AFTER:
                assert before["en_preferred"] == ""
                after["en_preferred"] = EN_AFTER[item]
            else:
                assert before["en_preferred"] == selections[item]["english_main"]
            confirmations.append({
                "item_id": item, "existing_term_id": term_id,
                "task_id": TASK,
                "scope": "existing TERM representation" if is_existing else "new local owner representation",
                "source": {"path": EY + "/" + source_name, "line_1_based": index,
                           "file_sha256": hashes[EY + "/" + source_name],
                           "canonical_record_sha256": record_hash(row)},
                "locked_evidence_locator": row["source_lock"],
                "before_FB": before, "after_producer_choice": after,
                "owner_route": "terms", "M2_kind_unchanged": official["kind"],
                "M2_anchor_unchanged": official["context_anchor"],
                "category_reason_adopted": row["category_reason"] if is_existing else row["route_reason"],
                "transcription_limit_adopted": (
                    "huan is the retrieval main; hai retained; author-specified pronunciation not established; san qu preserved"
                    if item == "NOM-003284" else row["transcription_note"]
                ),
                "retained_alternate": ALT_PINYIN if item == "NOM-003284" else "",
                "literary_constraints": "Inherited effective P/C/A applies with its source, quantity, modality, voice and disclosure limits; preparation text never restores superseded English.",
                "category_disposition": (
                    "adopt exact proposed fill" if is_existing and not row["category_before"]
                    else "inherit existing category unchanged" if is_existing
                    else "adopt neutral terms/other route; no conceptual identity change"
                ),
                "final_candidate_confirmed": False,
            })
    assert len({row["item_id"] for row in confirmations}) == 606

    deltas = [{
        "record_type": "localized_candidate_field_delta", "item_id": "NOM-003284",
        "carrier": {"path": "termbase/terms.tsv", "key": {"term_id": "TERM-1284"}, "existing_key_only": True},
        "before": {"pinyin": terms["TERM-1284"]["pinyin"]}, "after": {"pinyin": MAIN_PINYIN},
        "retained_alternate": ALT_PINYIN,
        "basis": [FG + "/reading-notes.md#NOM-003284", "producer-preparation.md: NOM-003284 section", "external-reading-note.md"],
        "decision_nature": "new producer choice for an unresolved retrieval field; not author-fixed pronunciation",
        "status": "producer preparation; not installed or accepted; final candidate not frozen",
    }]
    fn_deltas = {row["item_id"]: row for row in jsonl(FN2 + "/localized-after-delta.jsonl")}
    for item, after_en in EN_AFTER.items():
        inherited = fn_deltas[item]
        sel = selections[item]
        for field, value in inherited["before"].items():
            assert sel[field] == value, (item, field)
        assert inherited["after"]["english_main"] == after_en
        deltas.append({
            **inherited,
            "decision_nature": "inherit exact valid local adjudication; no new English selection",
            "inherited_delta_input": FN2 + "/localized-after-delta.jsonl",
            "status": "producer preparation; not installed or accepted; final candidate not frozen",
        })
        rid, tid = sel["rendering_id"], sel["standard_owner_id"]
        assert renders[rid]["item_id"] == item
        assert renders[rid]["english_form"] == sel["english_main"]
        assert terms[tid]["en_preferred"] == ""
        for carrier, key, field, before in (
            ("nomenclature/rendering-candidates.tsv", {"rendering_id": rid, "item_id": item}, "english_form", renders[rid]["english_form"]),
            ("termbase/terms.tsv", {"term_id": tid}, "en_preferred", terms[tid]["en_preferred"]),
        ):
            deltas.append({
                "record_type": "localized_candidate_field_delta", "item_id": item,
                "carrier": {"path": carrier, "key": key, "existing_key_only": True},
                "before": {field: before}, "after": {field: after_en},
                "basis": inherited["basis"],
                "conditions_inherited": inherited["after"],
                "decision_nature": "consistent existing-carrier propagation of valid local adjudication",
                "status": "producer preparation; not installed or accepted; final candidate not frozen",
            })
    assert len(deltas) == 7

    wanted = {"SU-001344-P0008"}
    for unit, first, last in ((1588, 24, 28), (1933, 33, 37), (1867, 4, 8), (1889, 26, 37)):
        wanted.update(f"SU-{unit:06}-P{n:04}" for n in range(first, last + 1))
    evidence = []
    with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8-sig") as handle:
        for lineno, line in enumerate(handle, 1):
            row = json.loads(line)
            if row["paragraph_id"] in wanted:
                assert digest(row["zh_critical"].encode("utf-8")) == row["critical_sha256"]
                evidence.append({"source_path": "build/manifests/paragraphs.jsonl", "line_1_based": lineno,
                                 "critical_source_version_sha256": CRITICAL,
                                 **{key: row[key] for key in ("paragraph_id", "source_unit_id", "zh_critical", "critical_sha256", "patch_ids")}})
    assert {row["paragraph_id"] for row in evidence} == wanted
    assert selections["NOM-001362"]["english_main"] == "soul of the Green Demon Scorpion"
    interfaces = {
        "task_id": TASK, "status": "producer preparation, final candidate not confirmed",
        "NOM-001362": {
            "before": "soul of the Green Demon Scorpion", "after": "soul of the Green Demon Scorpion",
            "existing_term_id": "TERM-0701", "existing_rendering_id": "REND-005217",
            "disposition": "retain exact own-package form; shared root is not globally closed by this preparation",
            "P": OTHER_P + "/literary.md:78", "C": OTHER_C + "/item-review.md:51", "A": OTHER_A,
            "use_limits": ["Full beast name modifies soul", "portions only where division is supported", "no four full independent beasts", "three-day/seven-day and nearly seventy percent sequence retained"],
            "source_link": "SU-001867-P0004 through P0006 links temple, emissaries and the imprisoned scorpion soul",
            "neighbor_inputs_from_dispatch_not_adjudicated_here": {
                "NOM-001340": "Green Devil emissary", "NOM-003336": "priest of the Green Devil",
                "NOM-001335/NOM-003126": "Green Demon [Scorpion]", "NOM-003125": "the Green Devil's roar",
            },
            "boundary": "Do not claim unrelated roots solely because packages differ; no global Devil/Demon replacement or other producer's decision."
        },
        "SU-001344-P0008": {
            "actual_item": "NOM-002009", "excluded_false_identity": "NOM-001344",
            "disposition": "inherit correct local soul-idiom assignment; no Yunkong identity research, M2 change or source emendation"
        },
    }
    manifest = {
        "schema": "scoped-producer-preparation-input-lock/v1", "task_id": TASK,
        "date": "2026-10-13", "formal_m2_snapshot_sha256": SNAPSHOT_HASH,
        "formal_m2_chinese_projection_sha256": ZH_HASH, "critical_source_version_sha256": CRITICAL,
        "files": inputs,
        "literary_reading_scope": "85 complete representation rationales, 521 precise fields, 132 category rationales, all nondefault reading notes; targeted P/C/A and source windows for dispatched exceptions. No claim to reread all 954 items' uses.",
        "reuse_scope": {"FD": "recorded 676 inputs / 549 outer / 544 candidate files, not replayed", "FN02": "recorded 39 objects / 30 deltas / 9 no-change, only two inherited deltas consumed here"},
        "final_candidate_confirmed": False,
    }
    report = {
        "scope_members": len(scope), "groups": GROUPS, "representation_confirmations": len(confirmations),
        "new_local_owners": len(ey_local), "existing_TERM_rows": len(ey_terms),
        "EY_proposed_pinyin_fills_adopted": 520, "EY_proposed_category_fills_adopted": 132,
        "existing_categories_retained": 389, "new_reading_choices": 1, "inherited_English_corrections": 2,
        "localized_carrier_deltas": len(deltas), "captured_source_paragraphs": len(evidence),
        "scoped_M2_identity_mismatches": 0,
        "status": "local reproducibility checks pass; no independent verification or acceptance claimed",
        "formal_writes": False, "new_standard_IDs_allocated": False, "final_candidate_confirmed": False,
    }
    generated = {
        "input-locks.json": bytes_json(manifest), "scope-inheritance.jsonl": bytes_jsonl(scope),
        "representation-confirmations.jsonl": bytes_jsonl(confirmations), "local-before-after.jsonl": bytes_jsonl(deltas),
        "source-evidence.jsonl": bytes_jsonl(evidence), "interface-dispositions.json": bytes_json(interfaces),
        "preparation-checks.json": bytes_json(report),
    }
    for name, data in generated.items():
        put(name, data)
    all_names = sorted([*generated, "producer-preparation.md", "external-reading-note.md", "prepare_artifacts.py"])
    output_lock = {
        "schema": "scoped-producer-preparation-output-lock/v1", "task_id": TASK,
        "status": "locked local preparation, not final package production or acceptance",
        "final_candidate_confirmed": False,
        "files": [{"path": name, "sha256": digest((OUT / name).read_bytes()), "bytes": (OUT / name).stat().st_size} for name in all_names],
        "self_hash": "Excluded; deliver separately. Future exact-combination confirmation requires a separate artifact, not overwriting this lock.",
    }
    put("output-locks.json", bytes_json(output_lock))
    print(json.dumps({**report, "output_lock_sha256": digest((OUT / "output-locks.json").read_bytes())}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
