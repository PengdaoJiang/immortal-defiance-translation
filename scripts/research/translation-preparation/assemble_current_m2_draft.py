"""Combine locked, already-adjudicated fragments into a fresh diagnostic draft.

No formal installation, status promotion, new judgment, or receipt issuance.
All inherited member projections are recomputed against the actual merged rows.
"""
from __future__ import annotations

import argparse
import ast
import copy
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

BASE = ROOT / "build/staging/m2-external-20261004-current-candidate"
NEG = ROOT / "build/cli-construction/root-m2-current-negative-exits-20261004-e2/input-dispositions.partial.json"
OLD_SOURCES = ROOT / "build/staging/m2-repair-20260828-candidate/research/sources.tsv"
SOURCE_KIND_NORMALIZATION = {
    "SRC-CPC-12371-XINGHUO-LIAOYUAN": "institutional-text-republication",
    "SRC-GMW-QINGYUAN-KANSHAN": "institutional-article",
    "SRC-AHTCM-YUANYIN": "institutional-scholarly-reference",
    "SRC-BJ-LANDSCAPE-BLUE-ROSE": "institutional-article",
    "SRC-BUCM-SIX-QI-YINYANG": "institutional-research-feature",
    "SRC-HUBEI-ANCESTRAL-RESIDENCE-RITE": "local-history-feature",
    "SRC-TCMB-METEOR-HAMMER": "government-collection-catalog",
    "SRC-UCAS-CLASSICAL-SWORD-DANCE": "university-course-report",
    "SRC-YAAN-MENGSHAN-DISCIPLE": "institutional-feature",
}


def locked(path, expected=None):
    digest = p.sha256_bytes(path.read_bytes())
    if expected and digest != expected:
        raise ValueError(f"Input drift: {path}")
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": digest}


def read_rows(path, header):
    return p._read_exact_tsv_rows(path, header, label=path.relative_to(ROOT).as_posix())


def append_unique(current, incoming, key, header):
    known = {row[key]: row for row in current}
    if len(known) != len(current):
        raise ValueError(f"Duplicate base {key}")
    added = 0
    for row in incoming:
        before = known.get(row[key])
        if before is not None:
            if any(before[column] != row[column] for column in header):
                raise ValueError(f"Conflicting {key}: {row[key]}")
        else:
            current.append(row)
            known[row[key]] = row
            added += 1
    return added


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--part", action="append", default=[], help="Locked helper payload directory")
    parser.add_argument("--names", help="A proposed, hash-recorded Chinese-only append table; no acceptance implied")
    parser.add_argument("--dawn", action="store_true", help="Apply the independently checked, already adjudicated dawn attachment")
    parser.add_argument("--dream", action="store_true", help="Map the independently adjudicated distinction between the dream-state and later art")
    parser.add_argument("--propose-unlink-dream-owner", action="store_true", help="Propose removing the incompatible old technique owner, subject to current PROJECT C/A")
    parser.add_argument("--adopt-source-fields", action="store_true", help="Apply the independently adjudicated 90-row source metadata correction")
    parser.add_argument("--exclude-unselected-source-tail", action="store_true", help="Exclude only the adjudicated 17 unused appended sources")
    parser.add_argument("--adopt-3053-source-closure", action="store_true", help="Apply the independently adjudicated single-item source selection closure")
    parser.add_argument("--adopt-name106", action="store_true", help="Apply the adjudicated 106-row Chinese projection and nine exact interface corrections")
    parser.add_argument("--prepare-project-manifest", action="store_true", help="Set final candidate manifest flags before locking PROJECT; does not accept or install it")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    if args.propose_unlink_dream_owner and not args.dream:
        raise ValueError("Dream owner proposal requires the adjudicated Chinese sense attachment")
    if args.adopt_3053_source_closure and not args.exclude_unselected_source_tail:
        raise ValueError("The 3053 closure requires the adjudicated current-source selection route")
    out = (ROOT / args.out).resolve()
    if not out.is_relative_to(ROOT / "build") or out.exists():
        raise ValueError("Use a fresh build directory")
    locks = [locked(NEG, "B2C3D98D822089341B6481C43F2EA162504A98319B1FD8341B501AEA16AB7EFF"),
             locked(OLD_SOURCES, "BAD97FDA4D70614E356844EB6F42D6567207D26874C251B76007280781216F9B"),
             locked(BASE / "task-receipts.tsv", "878894B9C11FE09E1465E2268CD3252CA0560E20B49CD81A71FC543386852E3A")]
    tables = {}
    for name, header in p.NOMENCLATURE_TABLE_SCHEMAS.items():
        path = BASE / "nomenclature" / f"{name}.tsv"
        locks.append(locked(path))
        tables[name] = read_rows(path, header)
    duplicate = next(row for row in tables["forms"] if row["form_id"] == "FORM-000545")
    retained = next(row for row in tables["forms"] if row["form_id"] == "FORM-000214")
    if ((duplicate["item_id"], duplicate["zh_form"], duplicate["context_anchor"]) !=
            ("NOM-001921", "茶境", "SU-000379-P0048") or
            (retained["item_id"], retained["zh_form"], retained["context_anchor"]) !=
            ("NOM-001921", "茶境", "SU-000359-P0058")):
        raise ValueError("Exact already-established duplicate-form mapping changed")
    tables["forms"] = [row for row in tables["forms"] if row["form_id"] != "FORM-000545"]
    locks.append(locked(ROOT / "data/governance/incidents/M2-ACCIDENTAL-PREWRITE-20260828.json"))
    dawn_changes, dawn_refs = [], []
    if args.dawn:
        dawn = ROOT / "build/cli-construction/resume-m2-dawn-and-literary115-20261004-g/job-01"
        dawn_refs = [locked(dawn / "item-fields.patch.json", "86A2484657C8E757004BE622C38B52887CCDE309AD2D2F70B2939592EE86FEBD"),
            locked(dawn / "forms.append.tsv", "425623ACADC716C99ABC6514A50E50246B3C4FADBAAE87E469DBB19F29DBE342"),
            locked(dawn / "identity-attachments.json", "19F6A6224586C1B4D709EE1230E225D255313662AE2B55D83D3D086C8CE46225"),
            locked(ROOT / "build/cli-construction/resume-m2-late280-dawn-counter-20261004-h/job-02/counter-review.md", "FC4EDB696F761568D8A91B0F48CE4B73154154B5872459FA3E62211C3CCF0EF8"),
            locked(ROOT / "data/nomenclature/discovery/r1-20260919-dawn-return-five-rework.adjudication.md", "64167D2B40E75DE434706C9B53D51E3F4262CD81706B947E7E2CFDDF4EB3127A")]
        locks.extend(dawn_refs)
        by_id = {row["item_id"]: row for row in tables["items"]}
        for update in p.load_json(dawn / "item-fields.patch.json")["updates"]:
            item = by_id[update["item_id"]]
            for change in update["fields"]:
                field = change["field"]
                if item[field] != change["original_value"]:
                    raise ValueError("Dawn before-image does not match current base")
                dawn_changes.append({"item_id": item["item_id"], "field": field,
                                     "before": item[field], "after": change["adopted_value"]})
                item[field] = change["adopted_value"]
        forms = read_rows(dawn / "forms.append.tsv", p.NOMENCLATURE_TABLE_SCHEMAS["forms"])
        existing = {(row["item_id"], row["zh_form"]) for row in tables["forms"]}
        if len(dawn_changes) != 13 or len(forms) != 5 or any((row["item_id"], row["zh_form"]) in existing for row in forms):
            raise ValueError("Dawn attachment scope or form uniqueness changed")
        append_unique(tables["forms"], forms, "form_id", p.NOMENCLATURE_TABLE_SCHEMAS["forms"])
    dream_changes, dream_refs = [], []
    if args.dream:
        dream = ROOT / "build/cli-construction/resume-m2-dream-identity-20261004-h/job-01"
        dream_refs = [locked(dream / filename, digest) for filename, digest in (
            ("item-fields.patch.json", "D00EBC53E6442D52C6900775C133B49EDCDE5A4E2FC7395DFE72BEB08A38B50E"),
            ("forms.patch.json", "0F979CCD206EDD871FEAE7E1BE83FAC975673EFA36B89DEA0AEE1DA12A74F6DF"),
            ("forms.append.tsv", "99D8D52498C0F47132C802F573937D705093FEDF458DBE2B6C3677E5C97642BC"),
            ("identity-attachments.json", "79A315138A592F0915D993FB24C9FD1C9486F990B0AE08F754DDD9C700A13DFA"))]
        origin_path = ROOT / "data/nomenclature/discovery/r1-20260919-retirement-three-rework.producer.json"
        dream_refs.extend((locked(origin_path, "793E1EB01A94BEB8316D0DE7C23F00CBACDDDF26D22E601792D8EED71966DD56"),
            locked(ROOT / "data/nomenclature/discovery/r1-20260919-retirement-three-rework.counter-review.md", "2DBDC1A957B928BC4CA51B224DAB36034C2B4781F394377B4DEA00F753E849C0"),
            locked(ROOT / "data/nomenclature/discovery/r1-20260919-retirements.adjudication.md", "27C506A4658ACF91D1C6DFE1E6277D3A037E185C7B1508FD34A9F3DCEFEB9BBB")))
        locks.extend(dream_refs)
        original = p.load_json(origin_path)
        attachment = p.load_json(dream / "identity-attachments.json")
        item_patch = p.load_json(dream / "item-fields.patch.json")
        form_patch = p.load_json(dream / "forms.patch.json")
        def component(ref, strip_notes=False):
            pointer = ref["pointer"]
            if strip_notes and pointer.endswith("/items_notes"):
                pointer = pointer.rsplit("/", 1)[0]
            value = original
            for key in pointer.strip("/").split("/"):
                value = value[int(key)] if isinstance(value, list) else value[key]
            if p.canonical_payload_sha256(value) != ref["canonical_sha256"]:
                raise ValueError("Dream original adjudicated component changed")
            return value
        for entry in attachment["adjudicated_item_attachments"]:
            for key in ("adopted_n1_component", "local_origin_claim_attachment", "retain_decision_component"):
                if key in entry:
                    component(entry[key])
        for table, key, patch in (("items", "item_id", item_patch), ("forms", "form_id", form_patch)):
            index = {row[key]: row for row in tables[table]}
            for update in patch["updates"]:
                row = index[update[key]]
                if p.canonical_payload_sha256(row) != update["before_record_sha256"]:
                    raise ValueError("Dream exact before-record changed")
                for change in update["fields"]:
                    field = change["field"]
                    authority = component(change["authority"]["producer_component"], strip_notes=True)
                    source_field = "items_notes" if table == "items" and field == "notes" else "owner" if field == "item_id" else field
                    if source_field in authority and change["adopted_value"] != authority[source_field]:
                        raise ValueError("Dream field differs from the original adopted component")
                    if row[field] != change["original_value"]:
                        raise ValueError("Dream field before-image changed")
                    dream_changes.append({"table": table, "id": row[key], "field": field,
                                          "before": row[field], "after": change["adopted_value"]})
                    row[field] = change["adopted_value"]
                if p.canonical_payload_sha256(row) != update["after_record_sha256"]:
                    raise ValueError("Dream exact after-record changed")
        proposed_form = form_patch["append"]
        source_form = component(proposed_form["authority"]["producer_component"])
        appended = read_rows(dream / "forms.append.tsv", p.NOMENCLATURE_TABLE_SCHEMAS["forms"])
        if len(appended) != 1 or appended[0] != proposed_form["record"]:
            raise ValueError("Dream append must equal the exact reserved form")
        if any(appended[0][field] != source_form["owner" if field == "item_id" else field]
               for field in ("item_id", "zh_form", "context_anchor", "relation_type", "notes")):
            raise ValueError("Dream append differs from the original adjudicated proposal")
        if any((row["item_id"], row["zh_form"]) == (appended[0]["item_id"], appended[0]["zh_form"]) for row in tables["forms"]):
            raise ValueError("Dream append duplicates an existing form")
        append_unique(tables["forms"], appended, "form_id", p.NOMENCLATURE_TABLE_SCHEMAS["forms"])
        for change in attachment["claim_lifecycle_differences"]:
            row = next(row for row in tables["chinese-origins"] if row["claim_id"] == change["claim_id"])
            if p.canonical_payload_sha256(row) != change["current_candidate_record_sha256"]:
                raise ValueError("Dream conflicting historical claim before-image changed")
            for field_change in change["field_differences"]:
                field = field_change["field"]
                if row[field] != field_change["before"]:
                    raise ValueError("Dream claim field before-image changed")
                dream_changes.append({"table": "chinese-origins", "id": row["claim_id"], **field_change})
                row[field] = field_change["after"]
            if p.canonical_payload_sha256(row) != change["proposed_record_sha256"]:
                raise ValueError("Dream claim after-image changed")
        anchor_check = item_patch["source_anchor_checks"]
        paragraphs = {row["paragraph_id"]: row for row in map(json.loads, (ROOT / "build/manifests/paragraphs.jsonl").read_text(encoding="utf-8").splitlines())}
        units = {row["source_unit_id"]: row for row in map(json.loads, (ROOT / "build/manifests/source-units.jsonl").read_text(encoding="utf-8").splitlines())}
        for entry in anchor_check["paragraph_anchors"]:
            if p.sha256_text(paragraphs[entry["anchor"]]["zh_critical"]) != entry["P_lock_sha256"]:
                raise ValueError("Dream adjudicated paragraph changed")
        for entry in anchor_check["heading_unit_record_checks"]:
            if p.canonical_payload_sha256(units[entry["anchor"].split("#")[0]]) != entry["P_unit_record_sha256"]:
                raise ValueError("Dream adjudicated heading unit changed")
        if len(dream_changes) != 11:
            raise ValueError("Expected five item, four form and two historical lifecycle field changes")
    owner_proposal = None
    if args.propose_unlink_dream_owner:
        row = next(row for row in tables["items"] if row["item_id"] == "NOM-000781")
        if (row["kind"], row["canonical_owner_id"]) != ("other", "TERM-0446"):
            raise ValueError("Dream owner proposal before-image changed")
        owner_proposal = {"item_id": "NOM-000781", "field": "canonical_owner_id", "before": "TERM-0446", "after": "",
            "status": "unaccepted-current-PROJECT-proposal",
            "reason": "The adopted dream-state sense is not the old technique owner. Propose leaving the Chinese item unlinked until the authorized naming stage; no legacy term row or English rendering changes. Independent current PROJECT C/A must examine this exact unlink."}
        row["canonical_owner_id"] = ""
    names_added = 0
    name_attachment_changes = []
    name_evidence = []
    if args.names:
        names_path = (ROOT / args.names).resolve()
        locks.append(locked(names_path))
        names = read_rows(names_path, p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"])
        if any(row["status"] != "proposed" or any(row[key] for key in
               ("pinyin_form", "recommended_strategy", "review_receipt_id")) for row in names):
            raise ValueError("New structure rows must remain Chinese-only proposed carriers")
        names_added = append_unique(tables["name-analysis"], names, "name_analysis_id", p.NOMENCLATURE_TABLE_SCHEMAS["name-analysis"])
        if names_path.name == "name-analysis.corrected.append.tsv":
            locked(names_path, "9FBE38E7FC778BD232B4AC77B4200D96E2306C90B7CD92C2A1527879B57EB846")
            name_evidence = [locked(names_path),
                locked(names_path.parent / "counter-review.md", "9E615B6182369DD4A3A2015A0A7B98132A896120470CA04CEA97BCEE8CCD3AF8"),
                locked(names_path.parent / "item-attachment-corrections.json", "A3138C932C6FC7D655DBB4E815BB28C0DD6177A1949A4831E57BF2C399ECDC1C"),
                locked(ROOT / "data/governance/incidents/m2-name-structure-20261004.adjudication.md")]
            locks.extend(name_evidence)
            locks.append(locked(names_path.parent / "corrected-special-sources.json", "4B5ECD3BC90A28E399F287EBD4768F9BA52F928BEB34CF09CACAE6F0F78EEF75"))
            name_attachment_changes = p.load_json(names_path.parent / "item-attachment-corrections.json")["changes"]
            owners = {row["item_id"]: row for row in tables["items"]}
            for change in name_attachment_changes:
                item = owners[change["item_id"]]
                if any(item[key] != value for key, value in change["before"].items()):
                    raise ValueError("Name attachment before-image changed")
                old_anchor = change["before"]["context_anchor"]
                new_anchor = change["after"]["context_anchor"]
                item.update(change["after"])
                if item["notes"].count("证据锚：" + old_anchor) != 1:
                    raise ValueError("Expected one precise item-note anchor to synchronize")
                item["notes"] = item["notes"].replace("证据锚：" + old_anchor, "证据锚：" + new_anchor)
    sources_path = BASE / "research/sources.tsv"
    locks.append(locked(sources_path))
    sources = read_rows(sources_path, p.RESEARCH_SOURCE_HEADER)
    old_sources = read_rows(OLD_SOURCES, p.RESEARCH_SOURCE_HEADER)
    used_old = {row["source_id"] for row in tables["chinese-origins"] if row["source_id"]}
    added_old_sources = append_unique(sources, [row for row in old_sources if row["source_id"] in used_old],
                                     "source_id", p.RESEARCH_SOURCE_HEADER)
    source_projections = []
    for row in sources:
        source_id = row["source_id"]
        if source_id not in SOURCE_KIND_NORMALIZATION:
            continue
        if row["source_kind"] != SOURCE_KIND_NORMALIZATION[source_id]:
            raise ValueError(f"Historical source vocabulary changed: {source_id}")
        before = {key: row[key] for key in ("tier", "source_kind", "authority_level")}
        row["source_kind"] = "institutional-reference"
        if source_id == "SRC-CPC-12371-XINGHUO-LIAOYUAN":
            if (row["tier"], row["authority_level"]) != ("primary-source", "institutional"):
                raise ValueError("Unexpected institutional republication classification")
            row["tier"] = "authoritative-reference"
        row["notes"] += "；当前未接受载荷的登记词汇投影：原分类=" + json.dumps(before, ensure_ascii=False, sort_keys=True) + "；保原页面性质及日期，不新认证其学术资格、最早源流或当前M2采用。"
        source_projections.append({"source_id": source_id, "before": before,
                                  "after": {key: row[key] for key in before}})
    if len(source_projections) != 9:
        raise ValueError("Expected precisely nine historical vocabulary projections")
    screening = copy.deepcopy(p.load_json(NEG))
    part_counts = []
    part_group_ids = set()
    local_note_projections = []
    last24_table_changes = []
    late219_table_changes = []
    late280_table_changes = []
    middle329_table_changes = []
    literary115_table_changes = []
    storage_linebreak_projections = []
    for part in args.part:
        directory = (ROOT / part).resolve()
        fragment_path = directory / "input-dispositions.fragment.json"
        claims_path, refs_path = directory / "chinese-origins.tsv", directory / "sources.tsv"
        locks.extend(locked(path) for path in (fragment_path, claims_path, refs_path))
        fragment = p.load_json(fragment_path)
        claims = read_rows(claims_path, p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"])
        if fragment_path == ROOT / "build/cli-construction/resume-m2-last24-payload-counter-20261004-g/job-01/payload/input-dispositions.fragment.json":
            last24_evidence = [
                locked(fragment_path, "6232516266B0BBCDA48CCF0FC9B06E4E1FFE2C28C7C50418FB66CB8A00F631EE"),
                locked(claims_path, "852DCA5010A619AA28BB63F8B41F1C175E0547A7A0EB54A8D9B95C072B697B4C"),
                locked(refs_path, "F91F8D64A66938D3132AC12960EEF96B8773BC50474D9470063155676F10FAE5"),
                locked(directory.parent / "counter-review.md", "5647357554F0D14F8075735A682923983111092C0C51CA9C9B05D1BF93D8B8AD"),
                locked(directory.parent / "field-deltas.json", "1DF82F0C3146402FD6B0EA8B4F2B657F876363A290A27448C2467559E62EBC5D"),
                locked(ROOT / "data/governance/incidents/m2-last24-payload-20261004.adjudication.md", "89AE674CCF8981222B73CC6DC14C8BC63479ADE28F9E7C5DFD43E08929A6EC52"),
            ]
            runtime = ROOT / "build/cli-construction/resume-m2-last24-payload-adjudicate-20261004-g/job-01"
            request = p.load_json(runtime / "request.json")
            if (request["status"], request["task_id"], request["exit_code"]) != (
                    "completed", "01a104eb-6cf4-7a71-a5d8-2f984e0b89d7", 0):
                raise ValueError("Independent last24 adjudication runtime not complete")
            last24_evidence.extend(locked(runtime / name) for name in ("request.json", "stdout.jsonl", "result.md", "adjudication.md"))
            locks.extend(last24_evidence)
            for change in p.load_json(directory.parent / "field-deltas.json")["deltas"]:
                if change["table"] not in {"items", "name-analysis", "chinese-origins"}:
                    continue
                matches = [row for row in tables[change["table"]]
                           if all(row[key] == value for key, value in change["key"].items())]
                if change["table"] == "chinese-origins" and not matches:
                    delivered = [row for row in claims if all(row[key] == value for key, value in change["key"].items())]
                    if len(delivered) != 1 or delivered[0][change["field"]] != change["after"]:
                        raise ValueError("Corrected incoming last24 claim does not match adopted after-image")
                    continue  # New claims arrive below in the complete corrected payload.
                if len(matches) != 1 or matches[0][change["field"]] != change["before"]:
                    raise ValueError("Last24 exact table before-image changed")
                matches[0][change["field"]] = change["after"]
                last24_table_changes.append(copy.deepcopy(change))
            if len(last24_table_changes) != 6:
                raise ValueError("Expected exactly six adopted literary cells in existing base tables")
            name = next(row for row in tables["name-analysis"] if row["name_analysis_id"] == "NAME-000852")
            if (name["status"], name["review_receipt_id"]) != ("reviewed", "RCP-20260828-0908"):
                raise ValueError("Unexpected NAME852 historical status")
            for field, value in (("status", "proposed"), ("review_receipt_id", "")):
                last24_table_changes.append({"table": "name-analysis", "key": {"name_analysis_id": "NAME-000852"},
                    "field": field, "before": name[field], "after": value,
                    "reason": "Independent A requires current review; old receipt did not sign these fields."})
                name[field] = value
            for group in fragment["dispositions"]:
                group["evidence"].extend(ref for ref in last24_evidence if ref not in group["evidence"])
        refs = read_rows(refs_path, p.RESEARCH_SOURCE_HEADER)
        added_claims = append_unique(tables["chinese-origins"], claims, "claim_id", p.NOMENCLATURE_TABLE_SCHEMAS["chinese-origins"])
        added_sources = append_unique(sources, refs, "source_id", p.RESEARCH_SOURCE_HEADER)
        groups = fragment["dispositions"]
        part_group_ids.update(group["group_id"] for group in groups)
        screening["dispositions"].extend(copy.deepcopy(groups))
        if fragment_path == ROOT / "build/cli-construction/resume-m2-first388-payload-counter-20261004-f/job-01/payload/input-dispositions.fragment.json":
            locked(fragment_path, "26351B7E3094B0ED8628C793690A83A6D0784D2E76AABD4D3F7962A4887AC5D0")
            decision = ROOT / "data/governance/incidents/m2-first388-payload-20261004.adjudication.md"
            changes_path = directory.parent / "field-changes.json"
            locks.extend([locked(decision), locked(changes_path, "2B3DBA97CEF7488B7836B69D82D3918A099BA60727CDC580621D2DDF3EA4DC20")])
            group_by_id = {group["group_id"]: group for group in groups}
            item_by_id = {row["item_id"]: row for row in tables["items"]}
            for change in p.load_json(changes_path)["changes"]:
                if change["table"] != "input-dispositions" or change["field"] != "in_book_interpretation":
                    continue
                group = group_by_id[change["row_id"]]
                if group["in_book_interpretation"] != change["after"] or len(group["item_ids"]) != 1:
                    raise ValueError("Locked local correction no longer matches delivered group")
                prefix = "当前有效差分（依锁定A/C，优先于下引历史摘要）="
                if not change["after"].startswith(prefix):
                    raise ValueError("Expected exact counter-review correction prefix")
                correction, separator, _ = change["after"][len(prefix):].partition("；当前候选items.notes（原样）=")
                if not separator or not correction:
                    raise ValueError("Missing precise local correction boundary")
                item = item_by_id[group["item_ids"][0]]
                before = item["notes"]
                item["notes"] = correction + "；当前限义依data/governance/incidents/m2-first388-payload-20261004.adjudication.md及其所锁C；原notes保留于未改base及锁定field-changes，不以旧冲突句作为当前结论。"
                local_note_projections.append({"item_id": item["item_id"], "before": before, "after": item["notes"], "counter_group_id": group["group_id"]})
            if {entry["item_id"] for entry in local_note_projections} != {"NOM-000287", "NOM-000439", "NOM-000440", "NOM-000857", "NOM-000971", "NOM-001062"}:
                raise ValueError("Expected exactly six adjudicated local-note corrections")
        if fragment_path == ROOT / "build/cli-construction/resume-m2-late219-counter-20261004-g/job-01/payload/input-dispositions.fragment.json":
            late_refs = [locked(fragment_path, "B2F57EFAAA95098C6868285795BAE09FC0E7F4577B99887D3456F244DC230A39"),
                locked(claims_path, "526C0C54737FB6D54A209144C94E715234D5C006138A68843ECD3CD53A88A6B0"),
                locked(refs_path, "AE90C620D536ED41844FE494FBA82A9D613356B2539269AFC2BA553A56AF7D04"),
                locked(directory.parent / "counter-review.md", "64247CAF59216A50012B3F787717B1379FC682A80B5F8BCBD6FBB474C9AB16C6"),
                locked(directory.parent / "field-changes.json", "8FB29CC9C1277E4991D7EBBA12368D0A054D6E1058CE1F5461A189D10F3DD57E"),
                locked(ROOT / "data/governance/incidents/m2-late219-payload-20261004.adjudication.md")]
            locks.extend(late_refs)
            owners = {row["item_id"]: row for row in tables["items"]}
            changed_ids = {f"NOM-{number:06d}" for number in (1645, 1651, 1936, 2251, 2450, 3161, 3221, 3251, 3291, 3320)}
            for group in screening["dispositions"][-len(groups):]:
                group["evidence"].extend(ref for ref in late_refs if ref not in group["evidence"])
                if len(group["item_ids"]) != 1 or group["item_ids"][0] not in changed_ids:
                    continue
                item = owners[group["item_ids"][0]]
                after = group["in_book_interpretation"]
                if not after.startswith("当前有效中文解释与限制（锁定C原行）="):
                    raise ValueError("Missing adopted late219 effective Chinese interpretation")
                late219_table_changes.append({"table": "items", "id": item["item_id"], "field": "notes", "before": item["notes"], "after": after})
                item["notes"] = after
            if len(late219_table_changes) != 10:
                raise ValueError("Expected ten exact late219 note synchronizations; dream identity is separate")
            name = next(row for row in tables["name-analysis"] if row["name_analysis_id"] == "NAME-000831")
            if (name["item_id"], name["status"], name["review_receipt_id"]) != ("NOM-003221", "reviewed", "RCP-20260828-0893"):
                raise ValueError("Unexpected NAME831 base state")
            if ("女性修士敬称" not in name["allusion_or_resonance"] or
                    name["relationship_scope"].count("寻找她") != 1 or name["disclosure_constraint"].count("她是否") != 1):
                raise ValueError("NAME831 exact source wording changed")
            replacements = {
                "allusion_or_resonance": "“战”与整体称谓“仙子”构成；本处名单不定性别，不证明神女或历史仙人；文本未说明称号缘起。",
                "relationship_scope": name["relationship_scope"].replace("寻找她", "寻找此人"),
                "disclosure_constraint": name["disclosure_constraint"].replace("她是否", "此人是否"),
                "status": "proposed", "review_receipt_id": "",
            }
            for field, after in replacements.items():
                late219_table_changes.append({"table": "name-analysis", "id": "NAME-000831", "field": field, "before": name[field], "after": after})
                name[field] = after
        if fragment_path == ROOT / "build/cli-construction/resume-m2-late280-dawn-counter-20261004-h/job-01/payload/input-dispositions.fragment.json":
            late_refs = [locked(fragment_path, "ACC6960B2E68FCEA0CDBA988688960ACD685FFC9C59CA5F43E553437D11A24D5"),
                locked(claims_path, "870D1FE6A2B17697196F00ADBCED534DFE4B7C86C2354FA9131E84FE2061D98C"),
                locked(refs_path, "EF4FAE1F0150674BA850DDC2C7C5EB1666D57EE7781D3C6316D457D70A709994"),
                locked(directory.parent / "counter-review.md", "6CB5F60B6F0AC215756FA682BAD2BDE6973E9C47AB2EC0CFC2941AD70E29FBC9"),
                locked(directory.parent / "field-changes.json", "4C36B1B5A99CB34F4CEF8ACC3B1E440A076664F8BCB80E1989DB32E60F4CA85E"),
                locked(ROOT / "data/governance/incidents/m2-late280-payload-20261004.adjudication.md")]
            locks.extend(late_refs)
            owners = {row["item_id"]: row for row in tables["items"]}
            delivered_groups = {group["group_id"]: group for group in groups}
            for record in p.load_json(directory.parent / "field-changes.json")["groups"]:
                for change in record["changes"]:
                    if change["field"] != "/in_book_interpretation":
                        continue
                    after = change["after"]
                    if delivered_groups[record["id"]]["in_book_interpretation"] != after:
                        raise ValueError("Late280 corrected interpretation differs from delivered group")
                    head, separator, tail = after.partition("；按既裁C/A落实的本项中文解释=")
                    value, end, _ = tail.partition("；锁C原成员行=")
                    if not head.startswith("当前词形=") or not separator or not end or not value:
                        raise ValueError("Missing exact late280 local explanation boundaries")
                    item = owners[record["item_id"]]
                    late280_table_changes.append({"table": "items", "id": item["item_id"], "field": "notes", "before": item["notes"], "after": value})
                    item["notes"] = value
            if len(late280_table_changes) != 24:
                raise ValueError("Expected precisely 24 adopted late280 local explanations")
            name = next(row for row in tables["name-analysis"] if row["name_analysis_id"] == "NAME-000810")
            if (name["item_id"], name["status"], name["review_receipt_id"]) != ("NOM-003127", "reviewed", "RCP-20260828-0878"):
                raise ValueError("Unexpected NAME810 source status")
            if "代理身份" not in name["allusion_or_resonance"] or "守护洲域" not in name["relationship_scope"]:
                raise ValueError("Unexpected NAME810 source wording")
            replacements = {
                "allusion_or_resonance": "“天牛”与“使者”构成当地称谓；首锚的魂认可为绿魔使者所判，不由“使者”常义推出力量授权、外交或抽象使命。",
                "relationship_scope": "天牛魂认可、融合、魂铠及暂获力量依小说当地表述；本条不从称谓补出代理授权或守护洲域职责。",
                "status": "proposed", "review_receipt_id": "",
            }
            for field, after in replacements.items():
                late280_table_changes.append({"table": "name-analysis", "id": "NAME-000810", "field": field, "before": name[field], "after": after})
                name[field] = after
            for group in screening["dispositions"][-len(groups):]:
                group["evidence"].extend(ref for ref in late_refs if ref not in group["evidence"])
        if fragment_path == ROOT / "build/cli-construction/resume-m2-middle329-counter-20261004-i/job-01/payload/input-dispositions.fragment.json":
            mid_refs = [locked(fragment_path, "C53F751522611AEABFA341F0E9F7DC7001E9506C776F0300385627E088118815"),
                locked(claims_path, "886BC1128D5AB7F76B6C07FC2DAE00966CAAEFB458916C864AB9157E46488816"),
                locked(refs_path, "BB7B3DBCD889F8E59289AE16A78B08A2121414A71E041DC6FBCEFAB1AD5E60D0"),
                locked(directory.parent / "counter-review.md", "38843AB1F9D204EC447D76BB345BAB7964B91E0818635893CC8CC5605E8DE13A"),
                locked(directory.parent / "reproduce.py", "559BB7EB542F04B91EC28CD845831347DF63E7C09CFFA1496263646DCCFDAD1E"),
                locked(ROOT / "data/governance/incidents/m2-middle329-payload-20261004.adjudication.md")]
            locks.extend(mid_refs)
            # Read the locked literal mapping, without executing helper code.
            tree = ast.parse((directory.parent / "reproduce.py").read_text(encoding="utf-8"))
            assignments = [node for node in tree.body if isinstance(node, ast.Assign)
                           and any(isinstance(target, ast.Name) and target.id == "CORRECTED_NOTES" for target in node.targets)]
            if len(assignments) != 1:
                raise ValueError("Expected one exact C literary note map")
            corrected_notes = ast.literal_eval(assignments[0].value)
            if set(corrected_notes) != {"NOM-001101", "NOM-001229", "NOM-001236", "NOM-001599", "NOM-001855", "NOM-002024"}:
                raise ValueError("M329 C note scope changed")
            by_item = {row["item_id"]: row for row in tables["items"]}
            by_group = {group["input_ids"][0][5:]: group for group in groups}
            for item_id in ("NOM-001164", "NOM-001614", "NOM-001734", "NOM-001962"):
                value = by_group[item_id]["in_book_interpretation"]
                prefix = "当前采用中文义与限制="
                if not value.startswith(prefix) or "；当地桥接=" not in value:
                    raise ValueError("M329 interface lacks the adopted C wording")
                corrected_notes[item_id] = value[len(prefix):] + "；完整限度：" + by_group[item_id]["limits"]
            for item_id, after in corrected_notes.items():
                row = by_item[item_id]
                middle329_table_changes.append({"table": "items", "id": item_id, "field": "notes", "before": row["notes"], "after": after})
                row["notes"] = after
            for name_id, item_id in {"NAME-001195": "NOM-001101", "NAME-001218": "NOM-001229", "NAME-001220": "NOM-001236",
                                    "NAME-000880": "NOM-001599", "NAME-000926": "NOM-001855"}.items():
                row = next(row for row in tables["name-analysis"] if row["name_analysis_id"] == name_id)
                if row["item_id"] != item_id or row["status"] not in {"reviewed", "proposed"}:
                    raise ValueError("M329 current Chinese name row identity changed")
                replacements = {"structure_type": "non-han-or-uncertain", "literal_elements": by_item[item_id]["zh_form"],
                                "allusion_or_resonance": corrected_notes[item_id], "status": "proposed", "review_receipt_id": ""}
                if name_id == "NAME-000926":
                    replacements["relationship_scope"] = "只归入本锚所指的云天内宗五品炼丹大师欧阳子；整体称名及姓氏可能的限制见本条所采中文义。"
                    replacements["notes"] = "中文结构按m2-middle329-payload-20261004.adjudication.md及其所锁C保留未定；不将道号式比较确定为非汉姓结构，不添加拼音或英语策略。当前字段须经PROJECT核对。"
                for field, after in replacements.items():
                    if row[field] != after:
                        middle329_table_changes.append({"table": "name-analysis", "id": name_id, "field": field, "before": row[field], "after": after})
                        row[field] = after
            for group in screening["dispositions"][-len(groups):]:
                group["evidence"].extend(ref for ref in mid_refs if ref not in group["evidence"])
        f198_original = ROOT / "build/cli-construction/resume-m2-four198-counter-20261004-h/job-01/payload"
        f198_repaired = ROOT / "build/cli-construction/resume-m2-four-retained-and-m3-list-20261004-i/job-01/payload"
        if fragment_path in {folder / "input-dispositions.fragment.json" for folder in (f198_original, f198_repaired)}:
            f198_refs = [locked(f198_original / "input-dispositions.fragment.json", "6AFBD9942E3B38DBFCE74D9F2519980239ED6CB00E95C1D3770EC65F346C5AE8"),
                locked(f198_original / "chinese-origins.tsv", "13DBA1B646CF123531FCE0361C5A3F5780BCB6E8CBDB6B75A0B7175F77DAD043"),
                locked(f198_original / "sources.tsv", "0995B31B2499BA22446B79EE8A0287A584F38A2DFF0FD4F9306B7D6A01AF191A"),
                locked(f198_original.parent / "counter-review.md", "955427B1FFDEE46C10F9B34410C59429ECE6D98DE9168005FD1C09E80392F3DD"),
                locked(ROOT / "data/governance/incidents/m2-four198-payload-20261004.adjudication.md")]
            locks.extend(f198_refs)
            for group in screening["dispositions"][-len(groups):]:
                group["evidence"].extend(ref for ref in f198_refs if ref not in group["evidence"])
            if directory == f198_repaired:
                four_refs = [locked(fragment_path, "96359817EEDE422FA99076265CB09E04EA5DCC837EEECBEAE71139F9B2C62D04"),
                    locked(claims_path, "961F6FF6DAB15F7C3D2D5191E257858E377342EC4BB41F853BF7BFC70755904C"),
                    locked(refs_path, "0995B31B2499BA22446B79EE8A0287A584F38A2DFF0FD4F9306B7D6A01AF191A"),
                    locked(ROOT / "build/cli-construction/resume-m2-four-retained-counter-20261004-j/job-01/counter-review.md", "918FAA7F0494C3723C77E6457D00564E24B62909A8B56E25E49660029C9FF1DE"),
                    locked(ROOT / "data/governance/incidents/m2-four-retained-20261004.adjudication.md")]
                locks.extend(four_refs)
                for group in screening["dispositions"][-len(groups):]:
                    if group["input_ids"] in [["item:" + iid] for iid in ("NOM-000459", "NOM-000640", "NOM-001309", "NOM-003191")]:
                        group["evidence"].extend(ref for ref in four_refs if ref not in group["evidence"])
        if fragment_path == ROOT / "build/cli-construction/resume-m2-literary115-counter-20261004-i/job-01/payload/input-dispositions.fragment.json":
            lit_refs = [locked(fragment_path, "B931E366356B8D45F04A59C582D17E24C1D691ABD30BF905334139F8BABDE9DC"),
                locked(claims_path, "4A4E407EC5A5722A69D8F3F22A6810632851717E5370179C616236A2135B93E0"),
                locked(refs_path, "3BC7709476CB99F99028B536F41724280D824A291A920BC646C5E2EC37ABD8B4"),
                locked(directory.parent / "counter-review.md", "C296492739663493CE7D0D755042E2EAABF1EEA1BE58E104D6E694711ABB9197"),
                locked(ROOT / "data/governance/incidents/m2-literary115-payload-20261004.adjudication.md")]
            locks.extend(lit_refs)
            # The reviewed payload uses quoted multiline cells; the production
            # TSV contract is single-line. Preserve every word and punctuation,
            # changing only line separators in these exact locked input cells.
            lit_source_ids = {row["source_id"] for row in read_rows(refs_path, p.RESEARCH_SOURCE_HEADER)}
            for table_name, rows, key, allowed_fields in (
                ("chinese-origins", claims, "claim_id", {"claim_text", "evidence_excerpt_or_fact"}),
                ("sources", [row for row in sources if row["source_id"] in lit_source_ids], "source_id", {"allowed_use"}),
            ):
                for row in rows:
                    for field, before in row.items():
                        if "\t" in before:
                            raise ValueError("Unexpected tab in locked L115 payload cell")
                        if "\r" not in before and "\n" not in before:
                            continue
                        if field not in allowed_fields:
                            raise ValueError("Unexpected multiline L115 field")
                        after = before.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
                        row[field] = after
                        storage_linebreak_projections.append({"table": table_name, "id": row[key], "field": field,
                            "before_sha256": p.sha256_text(before), "after_sha256": p.sha256_text(after),
                            "reason": "Only line separators become spaces for the existing single-line TSV contract; locked source bytes remain unchanged."})
            if len(storage_linebreak_projections) != 70:
                raise ValueError("Expected exactly 70 locked L115 multiline cells")
            notes = {
                "NOM-002484": "本书义：醍醐灌顶在三处保留不同动作和程度：271P25灵力涌来包裹元婴；946P21隐约抓到痕迹；1598P29明悟。构形：[醍醐]＋[灌顶]。辞书启悟、清凉舒适义及浇注比喻分别供当地理解，不把每例都写成顿悟，不添宗教灌顶仪式。首锚SU-000271-P0025。",
                "NOM-002227": "本书义：SU-000564-P0039中大罗剑宗男子所说“三天后，古道厅榭外”中的有名地点。构形：[古道]＋[厅榭]；保地点及外字。榭的建筑构件义有用，不推整词为历史地名，不补实际台制或相约双方身份。",
            }
            owners = {row["item_id"]: row for row in tables["items"]}
            old_dream = owners["NOM-003285"]["notes"]
            if old_dream.count("经历梦境后本心不动") != 1:
                raise ValueError("Expected the exact L115 dream chronology before-image")
            notes["NOM-003285"] = old_dream.replace("经历梦境后本心不动", "仍在梦境叙事中、县试后本心如旧") + "；本项为叙述意境比较，不据此认定角色正修禅或已醒梦。"
            for item_id, after in notes.items():
                row = owners[item_id]
                literary115_table_changes.append({"table": "items", "id": item_id, "field": "notes", "before": row["notes"], "after": after})
                row["notes"] = after
            name = next(row for row in tables["name-analysis"] if row["name_analysis_id"] == "NAME-000851")
            if (name["item_id"], name["status"], name["review_receipt_id"]) != ("NOM-003326", "reviewed", "RCP-20260828-0908"):
                raise ValueError("Unexpected NAME851 source state")
            for field, after in {"allusion_or_resonance": "五德三组传统用法只作多义提醒，不据此选定命名动机、德性或资质；称名结构由独立中文称名证据承担。",
                                 "status": "proposed", "review_receipt_id": ""}.items():
                literary115_table_changes.append({"table": "name-analysis", "id": "NAME-000851", "field": field, "before": name[field], "after": after})
                name[field] = after
            for group in screening["dispositions"][-len(groups):]:
                group["evidence"].extend(ref for ref in lit_refs if ref not in group["evidence"])
                iid = group["input_ids"][0].removeprefix("item:")
                if iid in notes:
                    group["in_book_interpretation"] = notes[iid]
        if fragment_path == ROOT / "build/cli-construction/resume-m2-tp96-counter-20261004-i/job-01/payload/input-dispositions.fragment.json":
            tp_refs = [locked(fragment_path, "2C8566003B60B581C4E9815B71C4A3A81600EF9D3C04C9B332D45A818B8C918B"),
                locked(claims_path, "D20E52917D5DF294E024476EE40A4D26F673BAAA1BAC4CCD59600A671E0E46E2"),
                locked(refs_path, "8625033B174B62C311496F84FD718F875DE7DF46B59F0A3EBEFE887A07245AE9"),
                locked(directory.parent / "counter-review.md", "1093548CB7B79ABEECD2B1F8F08A11FB1DD8B9FA88A5720C2A90740C81B58F14"),
                locked(directory.parent / "checked-inputs.md", "AE84FE83D95C671E2CA847D81D5A384DC03E078E251545E1271F3518DECDC74F"),
                locked(ROOT / "data/governance/incidents/m2-tp96-payload-20261004.adjudication.md")]
            locks.extend(tp_refs)
            for group in screening["dispositions"][-len(groups):]:
                group["evidence"].extend(ref for ref in tp_refs if ref not in group["evidence"])
        part_counts.append({"payload": part, "inputs": sum(len(g["input_ids"]) for g in groups),
                            "claims_added": added_claims, "sources_added": added_sources})
    groups = screening["dispositions"]
    if name_evidence or dream_refs:
        changed_ids = {"NOM-000927", "NOM-001413", "NOM-001497", "NOM-001498"} if name_evidence else set()
        if dream_refs:
            changed_ids.update({"NOM-000781", "NOM-001169"})
        name_item_ids = {row["item_id"] for row in names} if name_evidence else set()
        current_items = {row["item_id"]: row for row in tables["items"]}
        current_anchors = {}
        for filename, id_key, text_key, suffix in (
            ("paragraphs.jsonl", "paragraph_id", "zh_critical", ""),
            ("paratext.jsonl", "paragraph_id", "zh_critical", ""),
            ("source-units.jsonl", "source_unit_id", "heading_critical", "#heading"),
            ("volumes.jsonl", "volume_id", "heading_critical", "#heading"),
        ):
            for line in (ROOT / "build/manifests" / filename).read_text(encoding="utf-8").splitlines():
                record = json.loads(line)
                current_anchors[record[id_key] + suffix] = p.sha256_text(record[text_key])
        updated = []
        for original in groups:
            affected = [key for key in original["input_ids"] if key.startswith("item:") and key[5:] in changed_ids]
            remainder = [key for key in original["input_ids"] if key not in affected]
            slices = [original["input_ids"]]
            if affected and len(original["input_ids"]) > 1:
                if original.get("inherited_chain") or original["mode"] != "no-additional-external":
                    raise ValueError("Do not mechanically split positive or complex inherited groups")
                slices = ([remainder] if remainder else []) + [[key] for key in affected]
            for ids in slices:
                group = copy.deepcopy(original)
                if ids != original["input_ids"]:
                    group["input_ids"] = ids
                    group["item_ids"] = [key[5:] for key in ids]
                    anchor_ids = sorted({current_items[key[5:]]["context_anchor"] for key in ids})
                    group["local_anchors"] = [{"anchor": anchor, "sha256": current_anchors[anchor]} for anchor in anchor_ids]
                    if len(ids) == 1 and ids[0] in affected:
                        group["group_id"] += ("-DREAM-" if ids[0][5:] in {"NOM-000781", "NOM-001169"} else "-NAME-") + ids[0][5:]
                if any(key.startswith("item:") and key[5:] in name_item_ids for key in ids):
                    group["evidence"].extend(ref for ref in name_evidence if ref not in group["evidence"])
                if len(ids) == 1 and ids[0] in affected:
                    item_id = ids[0][5:]
                    group["identity_change"] = True
                    group["in_book_interpretation"] = current_items[item_id]["notes"]
                    if item_id in {"NOM-000781", "NOM-001169"}:
                        group["evidence"].extend(ref for ref in dream_refs if ref not in group["evidence"])
                        group["limits"] += "；当前梦道悟境／后创道术区别只继承retirements独立A及其精确组件；本组须在PROJECT核对实际映射，不升级其他负向项的checked范围。"
                    else:
                        group["limits"] += "；当前中文结构/定位差分依m2-name-structure-20261004.adjudication.md及其锁定C；本组需在PROJECT确切核对，不把其他未查负向项升级checked。"
                    anchor = current_items[item_id]["context_anchor"]
                    current_ref = {"anchor": anchor, "sha256": current_anchors[anchor]}
                    if current_ref not in group["local_anchors"]:
                        group["local_anchors"].append(current_ref)
                    for member in group.get("inherited_chain", {}).get("members", []):
                        if current_ref not in member["local_anchors"]:
                            member["local_anchors"].append(current_ref)
                updated.append(group)
        groups = screening["dispositions"] = updated
    # Current working context is not a replay of rejected associations or whole
    # historic decisions. Locked originals remain available for hash/audit only.
    context_retirements = {"whole_adjudication_tails_removed": 0, "closed_external_contexts_removed": 0,
                           "historical_exit_contexts_removed": 0, "removed_characters": 0}
    markers = ("本组所锁A完整采用范围（其他ID段仅限定各自输入，不作本输入事实）：",
               "原A完整锁稿随本组附入；其中未明确指向本ID的其他成员事实不移作本项事实：")
    current_items = {row["item_id"]: row for row in tables["items"]}
    exit_destinations = {"NOM-001189": "NOM-001289", "NOM-001199": "NOM-001289", "NOM-001240": "NOM-001062"}
    if args.dawn:
        exit_destinations["NOM-001729"] = "NOM-000878"
    retirement_ref = locked(ROOT / "data/nomenclature/discovery/r1-20260919-retirements.adjudication.md", "27C506A4658ACF91D1C6DFE1E6277D3A037E185C7B1508FD34A9F3DCEFEB9BBB")
    locks.append(retirement_ref)
    for group in groups:
        single_item = group["input_ids"][0][5:] if len(group["input_ids"]) == 1 and group["input_ids"][0].startswith("item:") else None
        if single_item in exit_destinations:
            if current_items[single_item]["research_status"] != "deprecated" or group.get("required_claim_ids") or group.get("inherited_chain"):
                raise ValueError("Existing exit record unexpectedly contains an active literary claim")
            retained = {key: group[key] for key in ("group_id", "input_ids", "local_anchors")}
            refs = [dawn_refs[-1]] if single_item == "NOM-001729" else [retirement_ref]
            retained.update(mode="historical-exit", item_ids=[], required_claim_ids=[], evidence=refs,
                destination=exit_destinations[single_item], identity_change=True,
                rationale="按既有独立A退出重复活动条目，仅保ID和去向用于覆盖对账；不重新生产、研究或挂接退出项。",
                limits="限定同指范围沿既裁；此记录不向后续提供旧正文、关联或待办，原审裁历史不作默认上下文。")
            context_retirements["removed_characters"] += len(json.dumps(group, ensure_ascii=False)) - len(json.dumps(retained, ensure_ascii=False))
            context_retirements["historical_exit_contexts_removed"] += 1
            group.clear()
            group.update(retained)
        elif dawn_refs and single_item in {"NOM-000875", "NOM-000877", "NOM-000878", "NOM-000880", "NOM-000881"}:
            group["evidence"].extend(ref for ref in dawn_refs if ref not in group["evidence"])
            group["in_book_interpretation"] = current_items[single_item]["notes"]
            anchor = current_items[single_item]["context_anchor"]
            if not any(entry["anchor"] == anchor for entry in group["local_anchors"]):
                if not name_evidence:
                    raise ValueError("Current anchor index is required for the dawn attachment")
                anchor_ref = {"anchor": anchor, "sha256": current_anchors[anchor]}
                group["local_anchors"].append(anchor_ref)
                for member in group.get("inherited_chain", {}).get("members", []):
                    if anchor_ref not in member["local_anchors"]:
                        member["local_anchors"].append(anchor_ref)
        for field in ("rationale", "limits", "in_book_interpretation", "later_translation_guidance"):
            value = group.get(field, "")
            cuts = [value.index(marker) for marker in markers if marker in value]
            if cuts:
                retained = value[:min(cuts)].rstrip()
                if not retained:
                    raise ValueError("Cannot remove the only current item-specific rationale")
                context_retirements["removed_characters"] += len(value) - len(retained)
                context_retirements["whole_adjudication_tails_removed"] += 1
                group[field] = retained
        if (group["group_id"] in part_group_ids and group["mode"] == "no-additional-external"
                and len(group["input_ids"]) == 1 and group["input_ids"][0].startswith("item:")
                and not group.get("identity_change")):
            if group.get("inherited_chain") or group["required_claim_ids"]:
                raise ValueError("Do not retire a selected cultural conclusion as an exclusion")
            replacements = {
                "rationale": "按所锁既有C/A结束本轮书外挂接；无需另研不等于删除小说条目。这里只保留覆盖对账去向，不下发被撤书外内容。",
                "in_book_interpretation": "有用的中文名称、当地义项与称名结构由当前items及name-analysis承载；本组不提供额外文化关联。",
                "limits": "不复活已裁撤的关联、来源内容或旧待办；不把无需追加解释成穷尽无源证明。原稿及审裁仅历史留存，不作默认生产输入。",
                "later_translation_guidance": "使用条目现存中文义项和适用称名结构；不消费本组已结束的书外关联。",
            }
            context_retirements["closed_external_contexts_removed"] += 1
            for field, value in replacements.items():
                context_retirements["removed_characters"] += len(group.get(field, "")) - len(value)
                group[field] = value
    # A corrected current interpretation must not carry the rejected old note
    # back into downstream reading through a copied source-claim annotation.
    # Touch only selected current claims; all unselected historical rows remain.
    selected_claims = {key for group in groups for key in group.get("required_claim_ids", [])}
    current_note_cleanup = []
    note_changes = [{"item_id": change["item_id"], "before": change["before"], "after": change["after"]}
                    for change in local_note_projections]
    note_changes.extend({"item_id": change["item_id"], "before": change["before"], "after": change["after"]}
                        for change in dawn_changes if change["field"] == "notes")
    for changes in (last24_table_changes, late219_table_changes, late280_table_changes, middle329_table_changes, literary115_table_changes, dream_changes):
        for change in changes:
            if change.get("table") == "items" and change.get("field") == "notes":
                item_id = change.get("id") or change.get("key", {}).get("item_id")
                if not item_id:
                    raise ValueError("Current note cleanup requires an exact item identity")
                note_changes.append({"item_id": item_id, "before": change["before"], "after": change["after"]})
    for change in note_changes:
        if not change["before"] or change["before"] == change["after"]:
            continue
        for row in tables["chinese-origins"]:
            if row["claim_id"] in selected_claims and row["item_id"] == change["item_id"] and change["before"] in row["notes"]:
                before = row["notes"]
                row["notes"] = before.replace(change["before"], change["after"])
                current_note_cleanup.append({"claim_id": row["claim_id"], "item_id": row["item_id"],
                    "before_sha256": p.sha256_text(before), "after_sha256": p.sha256_text(row["notes"]),
                    "reason": "Synchronize only the exact copied obsolete item note to the adopted current Chinese interpretation."})
        for group in groups:
            if group["input_ids"] == ["item:" + change["item_id"]] and change["before"] in group.get("in_book_interpretation", ""):
                before = group["in_book_interpretation"]
                group["in_book_interpretation"] = current_items[change["item_id"]]["notes"]
                current_note_cleanup.append({"group_id": group["group_id"], "item_id": change["item_id"],
                    "before_sha256": p.sha256_text(before), "after_sha256": p.sha256_text(group["in_book_interpretation"]),
                    "reason": "Drop the copied rejected local summary; retain adopted local meaning, source claims and group limits."})
            if group["input_ids"] == ["item:" + change["item_id"]]:
                for field in ("rationale", "limits", "later_translation_guidance"):
                    before = group.get(field, "")
                    if change["before"] in before:
                        group[field] = before.replace(change["before"], change["after"])
                        current_note_cleanup.append({"group_id": group["group_id"], "item_id": change["item_id"], "field": field,
                            "before_sha256": p.sha256_text(before), "after_sha256": p.sha256_text(group[field]),
                            "reason": "Replace only an exact copied obsolete item note; retain all other source and disclosure limits."})
    name106_changes, name106_sync, name106_groups = [], [], []
    if args.adopt_name106:
        directory = ROOT / "build/cli-construction/resume-m2-current-name106-counter-20261004-o/job-01"
        payload_path = directory / "name-fields-before-after.json"
        sync_path = directory / "synchronization-patch.json"
        refs = [locked(payload_path, "FD32BCF90A9CC71B9C13C8DC255DEA8BB87883275FCC95345DBCFA513BBB1385"),
            locked(sync_path, "21668C356931510C21E6CC10D8789E9554984D29B3CC119D7D579ACBE54DA9A2"),
            locked(directory / "counter-review.md", "B359BC92207AD423105853783EE0B27E9D0297E2BD6D6E095E235BC4977480CC"),
            locked(directory / "item-reviews.md", "375269B6D9780C6E6E4F8F2FDD7F2B9BCAF806AAA6DDD2E0F14AE7D5AB0594C5"),
            locked(ROOT / "build/cli-construction/resume-m2-current-name106-20261004-l/job-01/producer.md", "39CC83001CC4D3E6932BFC223DED174C2AA03C1CF3E1B41B4DEA982C50A874B6"),
            locked(ROOT / "data/governance/incidents/m2-current-name106-20261004.adjudication.md")]
        locks.extend(refs)
        payload = p.load_json(payload_path)
        fields = {"structure_type", "surname_zh", "given_name_zh", "literal_elements",
                  "allusion_or_resonance", "relationship_scope", "disclosure_constraint", "notes"}
        index = {row["name_analysis_id"]: row for row in tables["name-analysis"]}
        affected = set()
        if len(payload["rows"]) != 106 or len({row["name_analysis_id"] for row in payload["rows"]}) != 106:
            raise ValueError("The adopted name scope must be exactly 106 unique rows")
        for change in payload["rows"]:
            row = index[change["name_analysis_id"]]
            if set(change["before"]) != fields or set(change["after"]) != fields:
                raise ValueError("Name correction expands beyond eight Chinese fields")
            if (row["item_id"], current_items[row["item_id"]]["zh_form"]) != (change["item_id"], change["zh_form"]) or any(
                    row[key] != value for key, value in change["before"].items()):
                raise ValueError(f"Exact name before-image changed: {row['name_analysis_id']}")
            for field in fields:
                if row[field] != change["after"][field]:
                    name106_changes.append({"name_analysis_id": row["name_analysis_id"], "field": field,
                        "before": row[field], "after": change["after"][field]})
            row.update(change["after"])
            affected.update(change["current_group_ids"])
        if len(name106_changes) != 246 or len(affected) != 106:
            raise ValueError("Adopted name correction count changed")
        group_index = {row["group_id"]: row for row in groups}
        sync_rows = p.load_json(sync_path)["rows"]
        if len(sync_rows) != 9:
            raise ValueError("Expected exactly nine current-copy synchronization fields")
        for change in sync_rows:
            if change["table"] == "nomenclature/input-dispositions.json":
                if change["row_id"] != "M2-SCREEN-L499B-0064" or change["field"] not in {"rationale", "in_book_interpretation", "limits"}:
                    raise ValueError("Name synchronization expands disposition scope")
                target = group_index[change["row_id"]]
            else:
                table = {"nomenclature/items.tsv": "items", "nomenclature/chinese-origins.tsv": "chinese-origins"}[change["table"]]
                if change["field"] != "notes" or (table == "chinese-origins" and change["row_id"] not in selected_claims):
                    raise ValueError("Name synchronization changes a non-note or unselected claim")
                target = next(row for row in tables[table] if row[change["id_column"]] == change["row_id"])
            if target[change["field"]] != change["before"]:
                raise ValueError(f"Name synchronization before-image changed: {change['row_id']} {change['field']}")
            target[change["field"]] = change["after"]
            name106_sync.append(change)
        for group in groups:
            if group["group_id"] in affected:
                group["evidence"].extend(ref for ref in refs if ref not in group["evidence"])
                name106_groups.append(group["group_id"])
    source_3053_changes = []
    if args.adopt_3053_source_closure:
        directory = ROOT / "build/cli-construction/resume-m2-3053-source-carrier-counter-20261004-n/job-01"
        patch_path = directory / "selection-corrected.patch.json"
        refs = [locked(patch_path, "BB10CDE51B56C15CA3E0B5E24F0C227C03C04E2F621DAC28EAEE6ED0BD9B50D3"),
            locked(directory / "counter-review.md", "2A126B38EB3CF6744356E3CA8971F5DBD03859029388F51F20783E11872D9A95"),
            locked(ROOT / "build/cli-construction/resume-m2-3053-source-carrier-20261004-l/job-01/m2-3053-source-carrier-p.md", "F7E2CCA5CC2CAC4BECA28658DF889F27CF8BB60C8D50BF51C82192AE6BC4E5FA"),
            locked(ROOT / "data/governance/incidents/m2-3053-source-carrier-20261004.adjudication.md")]
        locks.extend(refs)
        update = p.load_json(patch_path)
        group = next(row for row in groups if row["group_id"] == "M2-SCREEN-L499B-0209")
        members = group["inherited_chain"]["members"]
        if len(members) != 1 or members[0]["item_id"] != "NOM-003053":
            raise ValueError("3053 current member scope changed")
        prefix = "dispositions[group_id=M2-SCREEN-L499B-0209]."
        targets = [(group, "required_claim_ids"), (members[0], "claim_ids"),
                   (members[0], "source_ids"), (group, "in_book_interpretation"), (group, "limits")]
        expected_paths = [prefix + field if target is group else
            prefix + "inherited_chain.members[item_id=NOM-003053]." + field for target, field in targets]
        if [change["path"] for change in update["changes"]] != expected_paths:
            raise ValueError("3053 adopted patch expands beyond five fields")
        for change, (target, field) in zip(update["changes"], targets):
            if target[field] != change["before"]:
                raise ValueError(f"3053 exact field before-image changed: {field}")
            target[field] = copy.deepcopy(change["after"])
            source_3053_changes.append(change)
        group["evidence"].extend(ref for ref in refs if ref not in group["evidence"])
        selected_claims = {key for row in groups for key in row.get("required_claim_ids", [])}
    input_ids = [key for group in groups for key in group["input_ids"]]
    if len(input_ids) != len(set(input_ids)) or len({g["group_id"] for g in groups}) != len(groups):
        raise ValueError("Duplicate disposition input/group across fragments")
    items = {row["item_id"]: row for row in tables["items"]}
    census = p.m2_external_input_census(items)
    if not set(input_ids) <= set(census):
        raise ValueError("Fragment contains an input outside the actual census")
    source_field_changes, source_field_refs, source_tail_removed = [], [], []
    if args.adopt_source_fields:
        directory = ROOT / "build/cli-construction/resume-m2-fullpool-source-fields-counter-20261004-k/job-01"
        corrected_path = directory / "sources.counter-proposed.tsv"
        source_field_refs = [
            locked(corrected_path, "AA17F7070E76F09DC7E9304832DA6319D0D8CC5B36EFC62510381C1F64B5EC3B"),
            locked(directory / "counter-review.md", "BD4FDF940A062C5CA7FE1F020306AE62ED10F9E916BB39548FD8300B0D85EB77"),
            locked(ROOT / "data/governance/incidents/m2-source-fields-20261004.adjudication.md", "AF21FA698D9B90F2BB14CDA2B076C3224D467AA573C095C55BE89BD7A836CC50")]
        locks.extend(source_field_refs)
        if p.sha256_text(p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, sources)) != "6943478E313B4CEC86BE935A4B80342D28CDB595FFDC8145233D805F6C8EAFA0":
            raise ValueError("Source-field review before-image changed")
        corrected = read_rows(corrected_path, p.RESEARCH_SOURCE_HEADER)
        if [r["source_id"] for r in sources] != [r["source_id"] for r in corrected]:
            raise ValueError("Source-field correction changes row identity or order")
        for before, after in zip(sources, corrected):
            changes = {key: {"before": before[key], "after": after[key]}
                       for key in p.RESEARCH_SOURCE_HEADER if before[key] != after[key]}
            if changes:
                if not set(changes) <= {"tier", "source_kind"}:
                    raise ValueError("Source-field correction changes unadjudicated factual fields")
                source_field_changes.append({"source_id": before["source_id"], "fields": changes})
        if len(source_field_changes) != 90:
            raise ValueError("Expected exactly 90 adopted source-field corrections")
        sources = corrected
    if args.exclude_unselected_source_tail:
        directory = ROOT / "build/cli-construction/resume-m2-v2-unselected-source-tail-counter-20261004-l/job-01"
        projection_path = directory / "source-tail-projection.json"
        locks.extend((locked(projection_path, "5192D8811CE23EEAEFE28082E01692FB7A68BFE1324064187B0FACB2D46A0861"),
            locked(directory / "counter-review.md", "85369F6398A200617AC9B6EFFB26453DCDF6A8A17A438CE3A195AC39917A1932"),
            locked(ROOT / "data/governance/incidents/m2-unselected-source-tail-20261004.adjudication.md")))
        formal_path = ROOT / "data/research/sources.tsv"
        locks.append(locked(formal_path, "E546C05DE99EA08F48C4BF4BAA974474D565754E0E9A4E2A577AF5DCAB41CE66"))
        formal_sources = read_rows(formal_path, p.RESEARCH_SOURCE_HEADER)
        if len(formal_sources) != 74 or sources[:len(formal_sources)] != formal_sources:
            raise ValueError("Formal source prefix changed")
        selected = {row["source_id"] for row in tables["chinese-origins"]
                    if row["claim_id"] in selected_claims}
        selected.update(claim["source_id"] for group in groups
            for member in group.get("inherited_chain", {}).get("members", [])
            for claim in member.get("external_claims", []))
        expected = {row["source_id"] for row in p.load_json(projection_path)["removals"]}
        if len(expected) != 17:
            raise ValueError("The adjudicated historical source tail is no longer exactly 17 rows")
        if args.adopt_3053_source_closure:
            expected.add("SRC-M2-L499B-029")
        actual = {row["source_id"] for row in sources[len(formal_sources):]} - selected
        if actual != expected or expected & selected:
            raise ValueError(f"Unselected source tail differs from the exact adopted scope: {sorted(actual ^ expected)}")
        source_tail_removed = [row["source_id"] for row in sources if row["source_id"] in expected]
        sources = [row for row in sources if row["source_id"] not in expected]
    source_metadata = {row["source_id"]: row for row in sources}
    changed_source_ids = {entry["source_id"] for entry in source_field_changes}
    claims_by_id = {row["claim_id"]: row for row in tables["chinese-origins"]}
    source_field_groups = []
    member_count = 0
    for group in groups:
        group_sources = {claims_by_id[key]["source_id"] for key in group.get("required_claim_ids", [])}
        group_sources.update(key for member in group.get("inherited_chain", {}).get("members", [])
                             for key in member.get("source_ids", []))
        if group_sources & changed_source_ids:
            group["evidence"].extend(ref for ref in source_field_refs if ref not in group["evidence"])
            source_field_groups.append(group["group_id"])
        for member in group.get("inherited_chain", {}).get("members", []):
            member["name_analysis_ids"] = sorted(row["name_analysis_id"] for row in tables["name-analysis"]
                if row["item_id"] == member["item_id"] and row["status"] in {"reviewed", "approved"})
            member["projection_sha256"] = p.canonical_payload_sha256(
                p._m2_external_inherited_member_projection(group, member, tables=tables, source_metadata=source_metadata))
            member_count += 1
    screening["notes"] = "当前未接受的实际合并候选；没有伪造未收到的输入去向、PROJECT检查或receipt。继承原TP迁移与每组完整P/C/A，当前行和来源重新绑定；原历史状态不自动成为本次接受。"
    nom = out / "nomenclature"
    nom.mkdir(parents=True)
    (out / "research").mkdir()
    for name, header in p.NOMENCLATURE_TABLE_SCHEMAS.items():
        path = nom / f"{name}.tsv"
        if name in {"chinese-origins", "forms"} or (name == "name-analysis" and (args.names or name106_changes or last24_table_changes or late219_table_changes or late280_table_changes or middle329_table_changes or literary115_table_changes)) or (name == "items" and (local_note_projections or name_attachment_changes or name106_sync or last24_table_changes or late219_table_changes or late280_table_changes or dawn_changes or dream_changes or middle329_table_changes or literary115_table_changes)):
            path.write_text(p._tsv_rows_text(header, tables[name]), encoding="utf-8", newline="")
        else:
            shutil.copyfile(BASE / "nomenclature" / path.name, path)
    (out / "research/sources.tsv").write_text(p._tsv_rows_text(p.RESEARCH_SOURCE_HEADER, sources), encoding="utf-8", newline="")
    historical_coverage = BASE / "nomenclature/n0-inventory-coverage.tsv"
    locks.append(locked(historical_coverage, "B93C2175CA90613D30191767C1403BE0E9CA6C7A1E4E324A9EE021DBBC91083A"))
    locked(p.N0_INVENTORY_COVERAGE_PATH, "B93C2175CA90613D30191767C1403BE0E9CA6C7A1E4E324A9EE021DBBC91083A")
    shutil.copyfile(historical_coverage, nom / "n0-inventory-coverage.tsv")
    shutil.copyfile(BASE / "task-receipts.tsv", out / "task-receipts.tsv")
    p.write_json(nom / "input-dispositions.json", screening)
    manifest = p.load_json(NEG.parent / "manifest.partial.json")
    manifest["screening_evidence"] = locked(nom / "input-dispositions.json")
    manifest["notes"] = screening["notes"]
    if args.prepare_project_manifest:
        manifest.update(inventory_frozen=True, chinese_research_complete=True)
    p.write_json(nom / "manifest.json", manifest)
    summary = {"input_total": len(census), "disposed_inputs": len(input_ids), "groups": len(groups),
               "inherited_members": member_count, "parts": part_counts, "historical_sources_restored": added_old_sources,
               "proposed_chinese_name_rows_added": names_added,
               "adjudicated_local_note_projections": local_note_projections,
               "adjudicated_name_attachment_changes": name_attachment_changes,
               "independently_adjudicated_last24_table_changes": last24_table_changes,
               "adjudicated_late219_table_changes": late219_table_changes,
               "adjudicated_late280_table_changes": late280_table_changes,
               "adjudicated_middle329_table_changes": middle329_table_changes,
               "adjudicated_literary115_table_changes": literary115_table_changes,
               "storage_linebreak_projections": storage_linebreak_projections,
               "current_context_retirements": context_retirements,
               "selected_current_note_synchronizations": current_note_cleanup,
               "inherited_dawn_attachment_changes": dawn_changes,
               "inherited_dream_attachment_changes": dream_changes,
               "unaccepted_dream_owner_proposal": owner_proposal,
               "proposed_source_vocabulary_projections": source_projections,
               "adjudicated_source_field_changes": source_field_changes,
               "source_field_review_attached_group_ids": source_field_groups,
               "unselected_appended_sources_excluded": source_tail_removed,
               "adjudicated_3053_source_selection_changes": source_3053_changes,
               "adjudicated_name106_field_changes": name106_changes,
               "adjudicated_name106_interface_synchronizations": name106_sync,
               "name106_review_attached_group_ids": name106_groups,
               "final_source_rows": len(sources),
               "prepared_project_manifest_only": args.prepare_project_manifest,
               "duplicate_form_projection": {"omitted_current_row": "FORM-000545", "retained_row": "FORM-000214",
                   "reason": "Same item and surface; later recurrence is not a new form. Original candidate remains unchanged; current PROJECT must inspect this mapping."},
               "missing_input_ids": sorted(set(census)-set(input_ids)), "input_locks": locks,
               "pipeline": locked(ROOT / "scripts/novel_pipeline.py"), "formal_installation": False}
    p.write_json(out / "assembly-summary.json", summary)
    config = p.load_config()
    _, _, lines, _ = p.read_and_validate_baseline(config)
    records, _ = p.apply_patches(lines, config)
    corpus = p.segment_corpus(records, lines, config)
    report = p.validate_nomenclature(corpus, screening["source_critical_sha256"], nomenclature_dir=nom,
        research_sources_path=out / "research/sources.tsv", receipt_path=out / "task-receipts.tsv",
        coverage_path=nom / "n0-inventory-coverage.tsv")
    p.write_json(out / "validation.json", report)
    print(json.dumps({k: summary[k] for k in ("input_total", "disposed_inputs", "groups", "inherited_members", "historical_sources_restored")}, ensure_ascii=False))
    print(json.dumps({"valid": report["valid"], "error_count": len(report["errors"]),
                      "first_errors": report["errors"][:3], "warnings": len(report["warnings"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
