from __future__ import annotations

import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any


REPO = Path(r".")
JOB = REPO / "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-02"
OUT = JOB / "build/chinese-successor-candidate"
BASE = REPO / "build/cli-construction/m3-current-adjudications-consolidation-20261011-dv/job-01/candidate-delivery-v7"
CRITICAL_SHA = "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0"
SNAPSHOT_SHA = "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA"
PROJECTION_SHA = "F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C"


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def rel(path: Path) -> str:
    return path.resolve().relative_to(REPO.resolve()).as_posix()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def load_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        rows = list(reader)
        return list(reader.fieldnames or []), rows


def save_tsv(path: Path, header: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=header, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def jsonl_rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def main() -> None:
    # This script only recreates its own job-local draft directory.
    job_build = (JOB / "build").resolve()
    out_resolved = OUT.resolve()
    if not out_resolved.is_relative_to(job_build):
        raise RuntimeError(f"output escaped this job build directory: {out_resolved}")
    if OUT.exists():
        shutil.rmtree(OUT)

    # Lock the sole permitted inherited package and its source layers.
    dv_handoff = BASE / "handoff-locks.json"
    if sha_file(dv_handoff) != "27DDCEE58CCDD93AC6FD94D23611F4D8132A7CEEB9467ACA0C1685403480AAE6":
        raise RuntimeError("DV v7 handoff lock mismatch")
    if sha_file(BASE / "delivery.md") != "495EEA3FC78515C3DF6DC46C7F25F2A40F8949DBD6ED81831FC0AC13C4183395":
        raise RuntimeError("DV v7 delivery lock mismatch")
    if sha_file(BASE / "input-locks.json") != "4D9268B498C650E7D46BC47B833D3D913E1D9BCFCE51D9DDD2281F51B201FF34":
        raise RuntimeError("DV v7 input lock mismatch")

    # Copy the formal current table tree as the candidate base. Do not import DV's DM tables.
    formal = REPO / "data/nomenclature"
    nout = OUT / "candidate/nomenclature"
    expected_formal_hashes = {
        "items.tsv": "79EAC255A448A7C89413F83FFC1D2EAD75B05B4D21AA9602951AA2F04ED317E6",
        "chinese-origins.tsv": "5AF334BC91D8590EECC456420B7B13BAE9634D3C38D40078108DD3C0478ABC21",
        "dossiers.tsv": "24F8C439675267F21C81D0469A3DC532AE084E93DBD67902D7EF7B24917AF4C9",
        "forms.tsv": "6BE89A7A945582D473DE83CB9AD2C20D8635F38B2AA625EADBC357097390283D",
        "name-analysis.tsv": "337C366DE6C1BF3D775C4D7E14E97B359E0269AB3E23D957D38A22A297C4999D",
        "english-precedents.tsv": "B66591E90649C03F2C84DC4CFB71D2BE6BE654D16989A7A172FD982DD846B424",
        "rendering-candidates.tsv": "8985BB0B40B2CA38FA0DED49E22AF106DE4513D964E7B9EA0F11B55CABB0FF00",
    }
    for filename, expected in expected_formal_hashes.items():
        if sha_file(formal / filename) != expected:
            raise RuntimeError(f"formal input hash mismatch: {filename}")
    nout.mkdir(parents=True, exist_ok=True)
    for source in formal.iterdir():
        if source.is_file():
            shutil.copy2(source, nout / source.name)

    source_registry = REPO / "data/research/sources.tsv"
    if sha_file(source_registry) != "BC698099FC9AED4E8542CE54A0CABEEE89404852DF096FC16C6345489628EBD7":
        raise RuntimeError("official source registry hash mismatch")
    research_out = OUT / "candidate/research/sources.tsv"
    research_out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_registry, research_out)

    # Rebind only the candidate manifest to the exact inherited 3765-input screening copy.
    formal_manifest = read_json(formal / "manifest.json")
    inherited_screen = REPO / formal_manifest["screening_evidence"]["path"]
    expected_screen_sha = formal_manifest["screening_evidence"]["sha256"]
    if sha_file(inherited_screen) != expected_screen_sha:
        raise RuntimeError("current M2 screening evidence hash does not match manifest")
    screening_out = nout / "input-dispositions.json"
    shutil.copy2(inherited_screen, screening_out)
    candidate_manifest = dict(formal_manifest)
    candidate_manifest["screening_evidence"] = {
        "path": rel(screening_out),
        "sha256": expected_screen_sha,
    }
    write_json(nout / "manifest.json", candidate_manifest)

    snapshot = REPO / "data/editorial/m2-chinese-nomenclature-snapshot.json"
    if sha_file(snapshot) != SNAPSHOT_SHA:
        raise RuntimeError("current M2 snapshot hash mismatch")
    snapshot_out = OUT / "candidate/m2/current-snapshot.json"
    snapshot_out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(snapshot, snapshot_out)

    # Source-version successor remains a distinct, pending D9A4 layer.
    source_candidate = BASE / "candidate/source-version-successor"
    shutil.copytree(source_candidate, OUT / "candidate/source-version-successor")

    # Read and verify the locked 19 inherited Chinese adjudications.
    refs_path = BASE / "candidate/chinese-successors/other-accepted-chinese-successor-A-refs.jsonl"
    if sha_file(refs_path) != "D46D1C7A7F639E4CDC09F20441CDAABBE104C9279B7FA169790588EA22812183":
        raise RuntimeError("DV v7 Chinese A reference index hash mismatch")
    inherited_refs = jsonl_rows(refs_path)
    if len(inherited_refs) != 19:
        raise RuntimeError(f"expected 19 inherited A refs, got {len(inherited_refs)}")
    a_refs: dict[str, dict[str, str]] = {}
    for entry in inherited_refs:
        source = REPO / entry["adjudication_path"]
        actual = sha_file(source)
        if actual != entry["adjudication_sha256"]:
            raise RuntimeError(f"adjudication changed since v7 lock: {entry['adjudication_id']}")
        a_refs[entry["adjudication_id"]] = {
            "path": entry["adjudication_path"],
            "sha256": actual,
        }

    extra_a = {
        "M3-organizations-additions-20261011-seven-final": (
            "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-seven-final/adjudication.md",
            "C5D174117369B7CB958AC37AA9E7CBE105937430077322FD5E4588D4B001A427",
        ),
        "M3-organizations-additions-20261011-chinese-final": (
            "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-chinese-final/adjudication.md",
            "9401730D18118DF5B6C1B0DFC54B86E11D112503F75D2D3E491A59A6E0D733E3",
        ),
        "M3-artifacts-20261011-two-notes-final": (
            "data/nomenclature/batches/attempts/M3-artifacts-20261011-two-notes-final/adjudication.md",
            "C2AB151CF5FE938B9A8A25BB14664771F6278F7C8D4CF0AA6675E09470123919",
        ),
        "M3-techniques-20261011-notes-roots-final": (
            "data/nomenclature/batches/attempts/M3-techniques-20261011-notes-roots-final/adjudication.md",
            "BF13956D1CCA8383815EF58F208715303062473162ECAD573F12921CBFDC999E",
        ),
        "M3-titles-20261011-fourteen-interfaces-final": (
            "data/nomenclature/batches/attempts/M3-titles-20261011-fourteen-interfaces-final/adjudication.md",
            "D0E393B981C9055170A2B067CC25B08A75085812FBAEFF9AA97BAF2864C4D51A",
        ),
        "M3-east-sea-20261011-local-final": (
            "data/nomenclature/batches/attempts/M3-east-sea-20261011-local-final/adjudication.md",
            "83D69002BF42A05ED7021C99ED95F298D197A9DC2203738C5C19E9DC9833BB3B",
        ),
    }
    for key, (path, expected) in extra_a.items():
        actual = sha_file(REPO / path)
        if actual != expected:
            raise RuntimeError(f"additional adjudication hash mismatch: {key}")
        a_refs[key] = {"path": path, "sha256": actual}

    # Lock direct producer payloads that supply exact, A-adopted fields.
    pfiles = {
        "hualing": "build/cli-construction/m3-resume-review-rework-20261007-ax/job-07/precise-chinese-delta.json",
        "persons": "build/cli-construction/m3-persons-chinese-local-producer-20261007-bt/job-01/nomenclature-successors.proposed.json",
        "species": "build/cli-construction/m3-ready-counters-species-local-20261007-by/job-03/nomenclature-successors.proposed.json",
        "ji": "data/nomenclature/batches/attempts/M3-ji-20261007-chinese-final/successors.locked.json",
        "qianfeng": "build/cli-construction/m3-four-local-closures-20261007-bq/job-02/old-new-payload.json",
        "organizations": "build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-01/chinese-attachment-proposals.json",
        "artifacts_de": "data/nomenclature/batches/attempts/M3-artifacts-20261011-chinese-partial/P-proposed-local-repair.json",
        "artifacts_cj": "build/cli-construction/m3-current-adjudications-consolidation-20261011-dv/job-01/candidate-delivery-v7/candidate/chinese-successors/artifacts-six-adopted-notes.jsonl",
        "artifacts_brush": "data/nomenclature/batches/attempts/M3-brush-20261011-chinese-final/P-proposed-local-repair.json",
        "artifacts_ds": "data/nomenclature/batches/attempts/M3-artifacts-20261011-two-notes-final/P-DS-proposed-two-notes.json",
        "ghost": "build/cli-construction/m3-ghost-illusion-final-20261007-cp/job-01/precise-delta.json",
        "places": "build/cli-construction/m3-places-minimum-chinese-20261007-cs/job-01/field-successors.json",
        "allusions": "build/cli-construction/m3-allusions-two-chinese-local-20261007-co/job-01/proposed-form-use.json",
        "techniques": "data/nomenclature/batches/attempts/M3-techniques-20261011-notes-roots-final/P-DP-chinese-successor.json",
        "east_sea": "data/nomenclature/batches/attempts/M3-east-sea-20261011-local-final/P-field-successors.json",
    }
    ppaths = {key: REPO / value for key, value in pfiles.items()}
    psha = {key: sha_file(path) for key, path in ppaths.items()}
    payloads = {key: read_json(path) if path.suffix == ".json" else jsonl_rows(path) for key, path in ppaths.items()}

    # Load candidate tables; direct item notes are applied only after exact old-value assertions.
    table_headers: dict[str, list[str]] = {}
    tables: dict[str, list[dict[str, str]]] = {}
    indexes: dict[str, dict[str, dict[str, str]]] = {}
    keys = {
        "items.tsv": "item_id",
        "name-analysis.tsv": "name_analysis_id",
        "forms.tsv": "form_id",
        "chinese-origins.tsv": "claim_id",
        "dossiers.tsv": "dossier_id",
    }
    for filename, key in keys.items():
        header, rows = load_tsv(nout / filename)
        table_headers[filename] = header
        tables[filename] = rows
        indexes[filename] = {row[key]: row for row in rows}
        if len(indexes[filename]) != len(rows):
            raise RuntimeError(f"duplicate key in {filename}")

    field_diffs: list[dict[str, Any]] = []
    conflicts: list[dict[str, Any]] = []
    origin_sidecar_only: list[dict[str, Any]] = []

    def add_item_note(item_id: str, old: str, new: str, source_name: str, a_id: str, detail: str = "") -> None:
        row = indexes["items.tsv"].get(item_id)
        if row is None:
            conflicts.append({"item_id": item_id, "field": "notes", "reason": "item missing from formal base", "source": source_name})
            return
        before = row["notes"]
        if before == new:
            state = "already-equal"
        elif before == old:
            state = "applied-to-job-candidate"
            row["notes"] = new
        else:
            state = "conflict"
            conflicts.append({"item_id": item_id, "field": "notes", "reason": "formal old value differs from locked A payload", "source": source_name, "current_sha256": sha_bytes(before.encode()), "expected_old_sha256": sha_bytes(old.encode()), "proposed_sha256": sha_bytes(new.encode())})
        field_diffs.append({
            "table": "items.tsv", "row_key": item_id, "field": "notes", "old": old, "new": new,
            "old_sha256_utf8": sha_bytes(old.encode()), "new_sha256_utf8": sha_bytes(new.encode()),
            "producer_payload": {"path": pfiles[source_name], "sha256": psha.get(source_name, "")},
            "adjudication": a_refs[a_id], "candidate_operation": state, "scope_note": detail,
            "formal_acceptance": False, "M2_subject_binding": "unbound",
        })

    def proposal(path: str) -> dict[str, Any]:
        return read_json(REPO / path)

    # Hualing, persons, species, and the later Ji successor.
    h = payloads["hualing"]
    add_item_note("NOM-000058", h["item_delta"]["old"], h["item_delta"]["new"], "hualing", "M3-hualing-20261007-chinese-local", "Exact complete notes successor; no owner/form/category/source change.")

    for change in payloads["persons"]["changes"]:
        if change.get("file", "").endswith("items.tsv"):
            add_item_note(change["key"], change["old"], change["new"], "persons", "M3-persons-20261007-chinese-local-final")

    species = payloads["species"]["successors"]
    species117 = next(row for row in species if row["item_id"] == "NOM-000117")
    add_item_note("NOM-000117", species117["item_changes"]["notes"]["old"], species117["item_changes"]["notes"]["new"], "species", "M3-species-20261007-chinese-local")
    ji = payloads["ji"]["successors"][0]
    add_item_note("NOM-002314", ji["item_changes"]["notes"]["old"], ji["item_changes"]["notes"]["new"], "ji", "M3-ji-20261007-chinese-final")

    q = payloads["qianfeng"]["item_changes"]
    add_item_note("NOM-000463", q["fields"]["notes"]["old"], q["fields"]["notes"]["new"], "qianfeng", "M3-qianfeng-20261007-chinese-local")

    org = payloads["organizations"]
    add_item_note("NOM-001434", org["item_notes_change"]["old"], org["item_notes_change"]["new"], "organizations", "M3-organizations-20261007-chinese-final")

    # Artifact notes: four DE values; six adopted CJ values from DV v7; then the Brush and DS successors.
    de = payloads["artifacts_de"]
    de_selected = {"NOM-000170", "NOM-000294", "NOM-002719", "NOM-000373"}
    for change in de["item_note_changes"]:
        if change["item_id"] in de_selected:
            add_item_note(change["item_id"], change["old_value"], change["new_value"], "artifacts_de", "M3-artifacts-20261011-chinese-partial")
    cj_rows = payloads["artifacts_cj"]
    if len(cj_rows) != 6:
        raise RuntimeError(f"DV v7 should contain six adopted artifact notes; got {len(cj_rows)}")
    for entry in cj_rows:
        if entry.get("status", "").startswith("adopted") and entry.get("field") == "notes":
            add_item_note(entry["item_id"], entry["payload"]["old_value"], entry["payload"]["new_value"], "artifacts_cj", "M3-artifacts-20261011-chinese-remaining")
    brush = payloads["artifacts_brush"]
    for change in brush.get("field_overrides", []):
        if change["item_id"] == "NOM-001663":
            add_item_note(change["item_id"], change["old_value"], change["new_value"], "artifacts_brush", "M3-brush-20261011-chinese-final")
    for change in payloads["artifacts_ds"]["item_note_changes"]:
        add_item_note(change["item_id"], change["old_value"], change["new_value"], "artifacts_ds", "M3-artifacts-20261011-two-notes-final", "DS complete new values supersede CJ pending values; do not apply CJ first.")

    ghost = payloads["ghost"]
    ghost_note = next(row for row in ghost["exact_table_deltas"] if row.get("path", "").endswith("items.tsv") and row.get("field") == "notes")
    add_item_note("NOM-003122", ghost_note["old"], ghost_note["new"], "ghost", "M3-ghost-illusion-20261007-chinese-final")

    # The 2026-10-07 places A accepts 01-04 and 06-08; 05 is superseded by the separate East Sea A.
    places = payloads["places"]["field_successors"]
    accepted_place_keys = {"successor-01", "successor-06"}
    for change in places:
        if change["change_key"] in accepted_place_keys and change.get("path", "").endswith("items.tsv"):
            add_item_note(change["row_key"]["item_id"], change["old"], change["new"], "places", "M3-places-20261007-chinese-partial")
    east = payloads["east_sea"]["field_successors"][0]
    if east["row_key"].get("item_id") != "NOM-000544" or east["field"] != "notes":
        raise RuntimeError("unexpected East Sea successor target")
    if sha_bytes(east["new"].encode("utf-8")) != "A5F42B2FA8FD61A24B1F6B44998602481E4C99BE840F5D3A0BE1469F4D9AE195":
        raise RuntimeError("East Sea adopted notes bytes do not match A")
    add_item_note("NOM-000544", east["old"], east["new"], "east_sea", "M3-east-sea-20261011-local-final", "Revision 3 only; predecessor successor-05 value is not consumed.")

    # DP contains exactly two adopted Chinese notes. X1/X2 readings remain excluded.
    techniques = payloads["techniques"]
    for change in techniques["条目说明候选"]:
        if change["编号"] in {"L1", "L2"}:
            add_item_note(change["对象"], change["完整旧值"], change["完整新值"], "techniques", "M3-techniques-20261011-notes-roots-final", "A adopts two notes; X1/X2 exclusive readings are not included.")

    # FORM note successors from the adopted places A have no receipt-bearing history in forms.tsv.
    for change in places:
        if change["change_key"] in {"successor-04", "successor-07", "successor-08"} and change.get("path", "").endswith("forms.tsv"):
            row = indexes["forms.tsv"].get(change["row_key"]["form_id"])
            state = "conflict"
            if row and row["notes"] == change["old"]:
                row["notes"] = change["new"]
                state = "applied-to-job-candidate"
            elif row and row["notes"] == change["new"]:
                state = "already-equal"
            else:
                conflicts.append({"form_id": change["row_key"]["form_id"], "field": "notes", "reason": "formal old value differs from locked A payload"})
            field_diffs.append({"table": "forms.tsv", "row_key": change["row_key"]["form_id"], "field": "notes", "old": change["old"], "new": change["new"], "producer_payload": {"path": pfiles["places"], "sha256": psha["places"]}, "adjudication": a_refs["M3-places-20261007-chinese-partial"], "candidate_operation": state, "formal_acceptance": False, "M2_subject_binding": "unbound"})

    # Candidate NAME rows preserve every predecessor row and stay proposed/unreceipted.
    name_additions: list[dict[str, str]] = []
    person_successors = [x for x in payloads["persons"]["changes"] if x.get("proposed_successor_row")]
    for change in person_successors:
        candidate = dict(change["proposed_successor_row"])
        if candidate["name_analysis_id"] not in indexes["name-analysis.tsv"]:
            candidate["status"] = "proposed"
            candidate["review_receipt_id"] = ""
            name_additions.append(candidate)
    q_name = payloads["qianfeng"]["name_changes"]
    old_q_name = dict(indexes["name-analysis.tsv"][q_name["selector"]["name_analysis_id"]])
    q_new = dict(old_q_name)
    for field, delta in q_name["fields"].items():
        q_new[field] = delta["new"]
    q_new["name_analysis_id"] = "NAME-001299"
    q_new["status"] = "proposed"
    q_new["review_receipt_id"] = ""
    if "NAME-001299" not in indexes["name-analysis.tsv"]:
        name_additions.append(q_new)
    if [row["name_analysis_id"] for row in name_additions] != ["NAME-001297", "NAME-001298", "NAME-001299"]:
        raise RuntimeError("NAME candidate reservation sequence changed")
    tables["name-analysis.tsv"].extend(name_additions)
    for row in name_additions:
        source_name = "qianfeng" if row["item_id"] == "NOM-000463" else "persons"
        field_diffs.append({"table": "name-analysis.tsv", "row_key": row["name_analysis_id"], "field": "row", "new": row, "predecessor": "preserved in candidate table", "producer_payload": {"path": pfiles[source_name], "sha256": psha[source_name]}, "candidate_operation": "append-proposed-row", "review_receipt_id": "", "adjudication": a_refs["M3-persons-20261007-chinese-local-final"] if source_name == "persons" else a_refs["M3-qianfeng-20261007-chinese-local"], "formal_acceptance": False})

    # FORM-000553 is the one adopted local form; the seven artifacts remain bounded-use sidecars.
    allusion_form = dict(payloads["allusions"]["item_issue_2009"]["candidate_form_row"])
    allusion_form["form_id"] = "FORM-000553"
    if "FORM-000553" not in indexes["forms.tsv"]:
        tables["forms.tsv"].append(allusion_form)
    field_diffs.append({"table": "forms.tsv", "row_key": "FORM-000553", "field": "row", "new": allusion_form, "producer_payload": {"path": pfiles["allusions"], "sha256": psha["allusions"]}, "candidate_operation": "append-adopted-local-use-row", "adjudication": a_refs["M3-allusions-two-chinese-20261007-partial"], "formal_acceptance": False, "M2_subject_binding": "unbound"})

    # Proposed origin successors are append-only candidate rows; all old claims and receipts remain intact.
    origin_additions: list[dict[str, str]] = []
    origin_maps: list[dict[str, Any]] = []
    origin_base = indexes["chinese-origins.tsv"]

    def append_origin(candidate_id: str, predecessor_id: str, new_fields: dict[str, Any], source_name: str, a_id: str, access_date: str, notes: str = "") -> None:
        old = origin_base.get(predecessor_id)
        if old is None:
            conflicts.append({"claim_id": predecessor_id, "reason": "predecessor origin missing"})
            return
        row = {key: "" for key in table_headers["chinese-origins.tsv"]}
        for key in ("item_id", "claim_type", "lineage", "source_id"):
            row[key] = old[key]
        row.update({key: str(value) for key, value in new_fields.items() if key in row and value is not None})
        row["claim_id"] = candidate_id
        row["accessed_at"] = access_date
        row["evidence_receipt_id"] = ""
        row["status"] = "proposed"
        if notes:
            row["notes"] = notes
        unsafe = [key for key, value in row.items() if any(char in str(value) for char in ("\t", "\r", "\n"))]
        if unsafe:
            origin_sidecar_only.append({"candidate_row": dict(row), "unsafe_tsv_fields": unsafe, "reason": "Exact adopted evidence contains TSV control characters; preserve exact payload in JSONL instead of normalizing or corrupting the formal table."})
            table_projection = "jsonl-sidecar-only-control-character"
        else:
            origin_additions.append(row)
            table_projection = "candidate-tsv-proposed-row"
        origin_maps.append({"reserved_claim_id": candidate_id, "successor_of": predecessor_id, "item_id": row["item_id"], "producer_payload": {"path": pfiles[source_name], "sha256": psha[source_name]}, "adjudication": a_refs[a_id], "status": "proposed", "evidence_receipt_id": "", "accessed_at": access_date, "candidate_table_projection": table_projection})
        field_diffs.append({"table": "chinese-origins.tsv", "row_key": candidate_id, "field": "append-only proposed claim successor", "predecessor_claim_id": predecessor_id, "predecessor_row": dict(old), "new_candidate_row": dict(row), "producer_payload": {"path": pfiles[source_name], "sha256": psha[source_name]}, "adjudication": a_refs[a_id], "candidate_operation": "append-proposed-row; preserve predecessor byte-for-byte", "formal_acceptance": False, "evidence_receipt_id": ""})

    # Ghost candidate is a new local-interpretation claim successor; the old claim remains supported and unchanged.
    ghost_origin = {x["field"]: x["new"] for x in ghost["exact_table_deltas"] if x.get("path", "").endswith("chinese-origins.tsv")}
    append_origin("ZHOR-020255", "ZHOR-005113", ghost_origin, "ghost", "M3-ghost-illusion-20261007-chinese-final", "2026-10-07", "Candidate successor; predecessor claim/date/receipt remain unchanged.")

    # The accepted Ji A supersedes the earlier species proposal for NOM-002314.
    ji_claim = ji["claim_successor"]
    append_origin("ZHOR-020256", "ZHOR-004197", ji_claim["new_fields"], "ji", "M3-ji-20261007-chinese-final", "2026-10-07", "Candidate successor; preserve predecessor ZHOR-004197 and its 2026-08-28 receipt.")

    # Dawang clan local claim successor; source and its prior row are retained.
    org_claim = payloads["organizations"]["claim_successor_proposal"]
    org_fields = {key: org_claim[key] for key in ("item_id", "claim_type", "lineage", "claim_text", "source_id", "locator", "evidence_excerpt_or_fact")}
    append_origin("ZHOR-020257", "ZHOR-005562", org_fields, "organizations", "M3-organizations-20261007-chinese-final", "2026-10-07", org_claim.get("limits", ""))

    # Artifact DE: the first is local critical-text successor; the second carries an existing source with inherited date.
    for proposal_row, candidate_id in zip(de["claim_successor_proposals"], ("ZHOR-020258", "ZHOR-020259")):
        fields = {key: proposal_row[key] for key in ("item_id", "claim_type", "lineage", "claim_text", "source_id", "locator", "evidence_excerpt_or_fact") if key in proposal_row}
        claim_notes = proposal_row.get("limits", proposal_row.get("proposed_notes", ""))
        access_date = proposal_row.get("source_access_date_inherited", proposal_row.get("local_source_read_date", "2026-10-11"))
        append_origin(candidate_id, proposal_row["supersedes_claim_id"], fields, "artifacts_de", "M3-artifacts-20261011-chinese-partial", access_date, claim_notes)

    # DP's two complete source-claim field successors. Keep the historic source dates/receipts in their old rows.
    for proposal_row, candidate_id in zip(payloads["techniques"]["来源挂接候选"], ("ZHOR-020260", "ZHOR-020261")):
        claim = proposal_row["原记录"]
        fields = {field: pair["新值"] for field, pair in proposal_row["文学字段完整候选"].items()}
        append_origin(candidate_id, claim["claim_id"], fields, "techniques", "M3-techniques-20261011-notes-roots-final", proposal_row["新增后继实际阅读日期"], "Append-only literary field successor; old source date and receipt are retained on predecessor.")

    # Places successor-02 is the adopted ZHOR-006049 claim_text change.
    place_claim = next(x for x in places if x["change_key"] == "successor-02")
    append_origin("ZHOR-020262", "ZHOR-006049", {"claim_text": place_claim["new"]}, "places", "M3-places-20261007-chinese-partial", "2026-10-07", "Candidate field successor only; predecessor source/date/receipt remain unchanged.")

    if [row["reserved_claim_id"] for row in origin_maps] != [f"ZHOR-{n:06d}" for n in range(20255, 20263)]:
        raise RuntimeError("ZHOR candidate reservation sequence changed")
    sidecar_only_claim_ids = [row["candidate_row"]["claim_id"] for row in origin_sidecar_only]
    expected_table_origin_ids = [f"ZHOR-{n:06d}" for n in range(20255, 20263) if f"ZHOR-{n:06d}" not in sidecar_only_claim_ids]
    if [row["claim_id"] for row in origin_additions] != expected_table_origin_ids:
        raise RuntimeError("candidate ZHOR table-safe sequence changed")
    tables["chinese-origins.tsv"].extend(origin_additions)

    # Candidate-only exact payloads for DOS successors and attachments that have no authorized table enum/receipt.
    dossier_successors: list[dict[str, Any]] = []
    for label, item_id, successor, a_id, producer in [
        ("species-117", "NOM-000117", species117["dossier_passage_successor"], "M3-species-20261007-chinese-local", "species"),
        ("ji-2314", "NOM-002314", ji["dossier_passage_successor"], "M3-ji-20261007-chinese-final", "ji"),
        ("places-8004", "NOM-001980", next(x for x in places if x["change_key"] == "successor-04"), "M3-places-20261007-chinese-partial", "places"),
    ]:
        dossier_successors.append({"key": label, "item_id": item_id, "payload": successor, "producer_payload": {"path": pfiles[producer], "sha256": psha[producer]}, "adjudication": a_refs[a_id], "candidate_status": "successor payload only; no new DOS artifact or receipt"})

    attachments = jsonl_rows(BASE / "candidate/chinese-successors/artifacts-seven-local-use-attachments.jsonl")
    if len(attachments) != 7:
        raise RuntimeError("expected seven artifact local-use attachments")
    # Title interface A is reviewed here only for fields that map to the Chinese table; the cited English carriers do not.
    title_nonapp = {
        "adjudication": a_refs["M3-titles-20261011-fourteen-interfaces-final"],
        "reviewed_scope": ["NOM-001498 water-daozi condition", "NOM-000851 callback"],
        "disposition": "No Chinese nomenclature table field is supported by the cited English carrier annotations; do not synthesize a Chinese origin/FORM row.",
    }

    # 37 adopted organization payloads: reserve NOM IDs only, retaining the exact labels as payload fields.
    reservations_path = REPO / "data/nomenclature/discovery/m3-organizations-37-id-reservation-20261011.json"
    if sha_file(reservations_path) != "5D77F3420A8774C3D7534261D47BF0E8507FD03FC09684804F36F4350649AC01":
        raise RuntimeError("37-ID reservation lock mismatch")
    reservation = read_json(reservations_path)
    reserved = {row["local_key"]: row for row in reservation["items"]}
    org_payloads = jsonl_rows(BASE / "candidate/chinese-successors/organizations-additions-37.jsonl")
    accepted_keys = {row["candidate_local_key"] for row in org_payloads}
    if len(org_payloads) != 37 or accepted_keys != set(reserved):
        raise RuntimeError("organization A payload and 37-ID reservation do not align")
    mapped_orgs = []
    for row in org_payloads:
        key = row["candidate_local_key"]
        mapped = dict(row)
        mapped["reserved_NOM_id"] = reserved[key]["item_id"]
        mapped["formal_NOM_id"] = None
        mapped["canonical_form_status"] = "pending real M2 P confirmation; input_label is not a canonical-form decision"
        mapped_orgs.append(mapped)

    org_dispositions_path = BASE / "candidate/chinese-successors/organizations-additions-source-dispositions.tsv"
    org_disp_header, org_disp_rows = load_tsv(org_dispositions_path)
    org_disp_key = org_disp_header[0]
    by_local_key: dict[str, list[dict[str, str]]] = {}
    for row in org_disp_rows:
        by_local_key.setdefault(row[org_disp_key], []).append(row)
    m2_additions = []
    for row in mapped_orgs:
        key = row["candidate_local_key"]
        m2_additions.append({
            "input_id": f"item:{row['reserved_NOM_id']}",
            "candidate_local_key": key,
            "A_adopted_chinese_payload": row["payload"],
            "candidate_source_dispositions": by_local_key.get(key, []),
            "external_positive_claims": [],
            "M2_screening_status": "pending separate M2 P/C/A and subject binding",
            "adjudication": a_refs["M3-organizations-additions-20261011-chinese-final"],
            "source_disposition_artifact": {"path": rel(org_dispositions_path), "sha256": sha_file(org_dispositions_path)},
        })
    if len(m2_additions) != 37 or any(not x["candidate_source_dispositions"] for x in m2_additions):
        raise RuntimeError("one or more new organization inputs lack their actual source disposition rows")

    # M2 carryover sidecars: preserve existing group rows byte-for-byte; add only explicit successor mappings.
    screen_doc = read_json(screening_out)
    groups = screen_doc.get("dispositions")
    if not isinstance(groups, list):
        raise RuntimeError("unrecognized M2 input-dispositions group schema")
    input_ids: set[str] = set()
    for group in groups:
        input_ids.update(group.get("input_ids", []))
    if len(groups) != 2118 or len(input_ids) != 3765:
        raise RuntimeError(f"M2 base screening changed: groups={len(groups)} inputs={len(input_ids)}")
    hualing_superseded_consumption = h.get("superseded_consumption", [])
    qianfeng_screening = payloads["qianfeng"]["screening_attachment_changes"]
    m2_successor_map = [
        {"kind": "Hualing superseded-consumption map", "payload": hualing_superseded_consumption, "producer_payload": {"path": pfiles["hualing"], "sha256": psha["hualing"]}, "adjudication": a_refs["M3-hualing-20261007-chinese-local"], "status": "seven exact downstream consumption references; old source rows remain unchanged"},
        {"kind": "Hualing screening delta", "payload": h["screening_delta"], "producer_payload": {"path": pfiles["hualing"], "sha256": psha["hualing"]}, "adjudication": a_refs["M3-hualing-20261007-chinese-local"], "status": "candidate successor map; current screening groups unchanged"},
        {"kind": "Qianfeng N02 screening attachment successor", "payload": qianfeng_screening, "producer_payload": {"path": pfiles["qianfeng"], "sha256": psha["qianfeng"]}, "adjudication": a_refs["M3-qianfeng-20261007-chinese-local"], "status": "exact local successor; retains 40-item group and other 39 members"},
    ]

    # Exact append-only source copy; no new source claims or mutations.
    source_registry_sha = sha_file(source_registry)
    if sha_file(research_out) != source_registry_sha:
        raise RuntimeError("research source registry copy is not byte-identical")

    # Save modified tables and all job-local candidate payloads.
    for filename, rows in tables.items():
        save_tsv(nout / filename, table_headers[filename], rows)
    write_jsonl(OUT / "candidate/chinese-successors/field-diff.jsonl", field_diffs)
    write_jsonl(OUT / "candidate/chinese-successors/origin-id-reservations.jsonl", origin_maps)
    write_jsonl(OUT / "candidate/chinese-successors/origin-successors-sidecar-only.jsonl", origin_sidecar_only)
    write_jsonl(OUT / "candidate/chinese-successors/dossier-successors.jsonl", dossier_successors)
    write_jsonl(OUT / "candidate/chinese-successors/artifact-use-attachments.jsonl", attachments)
    write_jsonl(OUT / "candidate/chinese-successors/organizations-37-reserved-map.jsonl", mapped_orgs)
    write_jsonl(OUT / "candidate/chinese-successors/m2-screening-additions-37.jsonl", m2_additions)
    write_jsonl(OUT / "candidate/chinese-successors/m2-existing-input-successors.jsonl", m2_successor_map)
    write_json(OUT / "candidate/chinese-successors/title-interface-nonapplicability.json", title_nonapp)
    shutil.copy2(org_dispositions_path, OUT / "candidate/chinese-successors/organizations-source-dispositions.tsv")
    shutil.copy2(BASE / "candidate/chinese-successors/organizations-additions-R040-use-addenda.tsv", OUT / "candidate/chinese-successors/organizations-R040-use-addenda.tsv")
    shutil.copy2(BASE / "candidate/chinese-successors/artifacts-two-local-claim-support-supplements.jsonl", OUT / "candidate/chinese-successors/artifact-claim-support-supplements.jsonl")
    pending_notes_path = BASE / "candidate/chinese-successors/pending-artifact-note-fields.jsonl"
    shutil.copy2(pending_notes_path, OUT / "candidate/chinese-successors/inherited-artifact-pending-mask-history.jsonl")
    ds_by_item = {row["item_id"]: row for row in payloads["artifacts_ds"]["item_note_changes"]}
    pending_resolution = []
    for row in jsonl_rows(pending_notes_path):
        final = ds_by_item.get(row["item_id"])
        pending_resolution.append({"inherited_pending_marker": row, "final_disposition": "superseded by the complete DS adopted value", "final_adjudication": a_refs["M3-artifacts-20261011-two-notes-final"], "final_payload": {"path": pfiles["artifacts_ds"], "sha256": psha["artifacts_ds"], "new_value": final["new_value"] if final else None}, "do_not_apply_inherited_pending_value": True})
    write_jsonl(OUT / "candidate/chinese-successors/artifact-pending-mask-resolution.jsonl", pending_resolution)
    shutil.copy2(refs_path, OUT / "candidate/chinese-successors/inherited-A-refs-19.jsonl")
    extra_ref_rows = [
        {"adjudication_id": key, "adjudication_path": value["path"], "adjudication_sha256": value["sha256"]}
        for key, value in sorted(a_refs.items()) if key not in {row["adjudication_id"] for row in inherited_refs}
    ]
    write_jsonl(OUT / "candidate/chinese-successors/additional-A-refs.jsonl", extra_ref_rows)
    evidence_dir = OUT / "candidate/evidence/adjudications"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    for a_id, ref in sorted(a_refs.items()):
        source = REPO / ref["path"]
        target = evidence_dir / f"{a_id}.md"
        shutil.copy2(source, target)
    seven_p = REPO / "data/nomenclature/batches/attempts/M3-organizations-additions-20261011-seven-final/P-candidate-dispositions.tsv"
    shutil.copy2(seven_p, OUT / "candidate/chinese-successors/organizations-seven-bounded-dispositions.tsv")
    shutil.copy2(BASE / "candidate/chinese-successors/organizations-additions-layer.json", OUT / "candidate/chinese-successors/organizations-additions-layer.json")

    producer_locks = [{"label": key, "path": pfiles[key], "sha256": psha[key]} for key in sorted(pfiles)]
    producer_locks.extend([
        {"label": "organizations-37-reservation", "path": rel(reservations_path), "sha256": sha_file(reservations_path)},
        {"label": "organizations-source-dispositions", "path": rel(org_dispositions_path), "sha256": sha_file(org_dispositions_path)},
        {"label": "organizations-seven-P-dispositions", "path": rel(seven_p), "sha256": sha_file(seven_p)},
    ])
    write_json(OUT / "candidate/producer-input-locks.json", {"count": len(producer_locks), "inputs": producer_locks})

    # Current and pending source layers remain explicitly separate.
    source_binding = {
        "status": "candidate only; no M1/M2 source binding or receipt",
        "current_formal": {"critical_sha256": CRITICAL_SHA, "m2_snapshot_sha256": SNAPSHOT_SHA, "chinese_projection_sha256": PROJECTION_SHA, "installed_patch_set": "7A44; unchanged"},
        "pending_source_successor": {"critical_sha256": "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A", "patch_set": "DO30 candidate; not installed", "DR_handoff": "07B87DAE34B649CB93DA3C6C5F46D01640B463DAE0844E531358941B7F2A20B8", "DX_P_handoff": "5FF94ECA5E82A8B088A805052BB66DBF5E3787BCEA83AD13DFCF608406518786", "EB_counter-review": "in flight; no accepted M1 successor chain"},
        "pending_source_layer_hashes": {"successor_status_sha256": sha_file(OUT / "candidate/source-version-successor/successor-status.json"), "source_version_impact_sha256": sha_file(OUT / "candidate/source-version-successor/source-version-impact.json"), "candidate_patch_additions_sha256": sha_file(OUT / "candidate/source-version-successor/candidate-patch-additions.json"), "candidate_patch_ledger_sha256": "EDEE72D5AE94D31E4DEF6242BD83AC677088E9AA59F22135D3B976ED4B653586", "candidate_critical_sha256": "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"},
        "derived_hash_differences_preserved": read_json(OUT / "candidate/source-version-successor/source-version-impact.json")["candidate_source_version"],
        "line_mapping": {"source_physical_line": 126983, "generated_critical_line": 126984},
        "source_candidate_directory": "candidate/source-version-successor/",
        "notes": "B571 remains the table and anchor baseline. D9A4 is a separately copied pending source candidate; no field is silently rebound to it.",
    }
    write_json(OUT / "candidate/source-version-binding.json", source_binding)

    byte_preservation = {
        "official_inputs": {name: {"sha256": expected, "candidate_sha256": sha_file(nout / name), "byte_identical": sha_file(nout / name) == expected} for name, expected in expected_formal_hashes.items() if name in {"english-precedents.tsv", "rendering-candidates.tsv"}},
        "source_registry": {"sha256": sha_file(source_registry), "candidate_sha256": sha_file(research_out), "byte_identical": sha_file(research_out) == sha_file(source_registry)},
        "source_records_changed": False,
        "formal_repository_changed": False,
    }
    write_json(OUT / "candidate/byte-preservation.json", byte_preservation)

    # Reserve only ids justified by adopted payloads; new rows stay proposed and unreceipted.
    id_map = {
        "formal_current_maxima": {"FORM": 552, "NAME": 1296, "ZHOR": 20254, "DOS": 8008},
        "candidate_assignments": [
            {"table": "forms.tsv", "id": "FORM-000553", "source": "魂飞破散 local use"},
            {"table": "name-analysis.tsv", "id": "NAME-001297", "source": "persons NOM-003087"},
            {"table": "name-analysis.tsv", "id": "NAME-001298", "source": "persons NOM-003250"},
            {"table": "name-analysis.tsv", "id": "NAME-001299", "source": "Qianfeng NOM-000463"},
            *origin_maps,
        ],
        "not_reserved": ["DOS: no new dossier artifact is authored by this mechanical job; locked DOS changes are sidecar-only"],
    }
    write_json(OUT / "candidate/id-reservations.json", id_map)

    # A candidate identity is sourced only from this job's host-maintained first thread.started record.
    stdout_path = JOB / "stdout.jsonl"
    first_line = stdout_path.read_text(encoding="utf-8-sig").splitlines()[0]
    first_event = json.loads(first_line)
    if first_event.get("type") != "thread.started" or not first_event.get("thread_id"):
        raise RuntimeError("host stdout has no first thread.started identity")
    handoff = {
        "schema_version": 1,
        "artifact": "Chinese M2 successor candidate preparation",
        "status": "frozen job-local candidate; not accepted, not installed; no P/C/A receipt",
        "role": "mechanical extraction, table projection, identifier reservation and standard precheck only",
        "preparation_task": {"task_id": first_event["thread_id"], "identity_source": "stdout.jsonl first thread.started", "path": rel(stdout_path), "line": 1},
        "base_delivery": {"path": rel(BASE), "handoff_sha256": sha_file(dv_handoff), "delivery_sha256": sha_file(BASE / "delivery.md"), "input_locks_sha256": sha_file(BASE / "input-locks.json")},
        "base_versions": {"critical_sha256": CRITICAL_SHA, "m2_snapshot_sha256": SNAPSHOT_SHA, "chinese_projection_sha256": PROJECTION_SHA},
        "A_refs_inherited": 19,
        "A_refs_additional": len(extra_ref_rows),
        "A_docs_copied_as_read_only_evidence": len(a_refs),
        "item_note_successors": len([row for row in field_diffs if row.get("table") == "items.tsv"]),
        "candidate_NAME_rows": len(name_additions),
        "candidate_FORM_rows": 1,
        "candidate_ZHOR_rows": len(origin_maps),
        "candidate_ZHOR_table_rows": len(origin_additions),
        "organization_inputs": len(m2_additions),
        "inherited_screening": {"groups": len(groups), "unique_inputs": len(input_ids), "sha256": expected_screen_sha},
        "formal_writes": False,
        "acceptance_claimed": False,
    }
    write_json(OUT / "handoff-locks.json", handoff)
    write_json(OUT / "field-conflicts.json", {"count": len(conflicts), "conflicts": conflicts})

    # Hash every generated output except the handoff index itself.
    output_locks = []
    for path in sorted(OUT.rglob("*")):
        if path.is_file() and path.name != "output-locks.json":
            output_locks.append({"path": path.relative_to(OUT).as_posix(), "sha256": sha_file(path), "bytes": path.stat().st_size})
    write_json(OUT / "output-locks.json", {"count": len(output_locks), "files": output_locks})

    delivery = f"""# 中文后继候选交付

状态：job-local 机械准备稿，冻结供真实 M2 P 确认；未安装、未接受，无 P/C/A 收据。执行身份仅取本 job 宿主 `stdout.jsonl` 首个 `thread.started`，见 `handoff-locks.json`。

## 基底与范围

- 唯一合并基底为 DV `candidate-delivery-v7`，交接锁 `{sha_file(dv_handoff)}`；候选 nomenclature 表逐字复制当前正式表后做受裁中文差分，不使用 DV 的 DM 表冒充 M2 历史。
- 正式版本仍为 B571 `{CRITICAL_SHA}`、M2 快照 D82B `{SNAPSHOT_SHA}`、中文 projection F0CA `{PROJECTION_SHA}`。D9A4 在 `candidate/source-version-successor/` 单独保留为待 DR／有效 M1 链的源版本层，不绑定、不安装；保留物理行 126983 与生成行 126984 的区别。
- `candidate/nomenclature/` 覆盖现有 3338 个正式对象行。已裁出的 37 个组织中文对象采用 reservation 中 NOM-003359—003395 的稳定 local_key 映射，完整载荷在 `organizations-37-reserved-map.jsonl`；canonical form、正式 NOM 行、owner 和 M2 subject 仍待真实有限 M2 P 确认，因此没有把 slash 标签或七项 held issue 伪装成表层裁定或额外对象。

## 已投影与候选后继

- items.notes 精确旧值守卫后投影 {len([row for row in field_diffs if row.get('table') == 'items.tsv'])} 个采用后继；两项 artifacts DS 只取其完整新值。forms.tsv 追加 FORM-000553；name-analysis.tsv 追加 NAME-001297—001299，旧 NAME 实字和历史收据保留。ZHOR-020255—020262 是八条稳定预留的 append-only `proposed` 空收据后继；七条写入候选 TSV，一条因原载荷含 TSV 控制字符而只保存在精确 JSONL sidecar，旧 claim、日期及收据不覆盖。逐字段旧／新值、SHA、P/A 路径见 `candidate/chinese-successors/field-diff.jsonl`。
- TSV 控制字符受限的来源后继为 {', '.join(sidecar_only_claim_ids) or '无'}；原载荷留在 `origin-successors-sidecar-only.jsonl`，不压平内容、不写入损坏的 TSV 行，其 ID 映射仍稳定保留。
- DOS-008004 等有锁定本书义后继的 dossier 字段另置 `dossier-successors.jsonl`，未借旧 dossier receipt 背书新值，也未虚构 DOS 文书或编号。
- 七个器物局部用法附件及两项 ZHOR 本地 source-support 按真实 A 原 payload 单独挂接；不改写既有支持行，不将 `speaker-and-referent-context` 填成 FORM enum。37 组织外源去向保留已裁 69 行 source dispositions 与两项 R040 use addenda；不新增文化正面 claims。
- 1498 水道子条件位与 851 回指已核对标题 A；仅有英语载体札记而无正式中文表字段者不造中文 origin／FORM。X1/X2 排他读法、未裁 DN/DU/EA 均不消费。

## M2 筛查与版本绑定

- 继承的 input-dispositions 原件 SHA `{expected_screen_sha}` 保持 **2118 组／3765 个唯一输入**；27 项有限负查与茶境责任沿旧锁不重开。37 个真实新增 input 以独立 `m2-screening-additions-37.jsonl` 提供其 A 载荷、source dispositions 与保留证据，状态全为待 M2 P/C/A，不伪造完成组或收据。
- Hualing 的旧消费摘要和乾风 N02 组变化以 `m2-existing-input-successors.jsonl` 记录精确后继映射；旧组原文不改。无关 N0 历史范围不重新打开。
- 英语先例表、rendering 表及 `data/research/sources.tsv` 候选副本字节保持一致，详见 `byte-preservation.json`。source registry 不追加、改写或伪造来源记录。

## 标准预检

本脚本生成 M2 表／subject 预检报告；结果和具体批链／PROJECT 继承分类见 `precheck/`。D82B 仍是当前已接受快照；本候选并未绑定新的 M1 critical、M2 PROJECT subject 或正式 receipt。预检只用于定位待后继范围，不是验收或文学判断。

主任务仍须审核范围、版本和接口并受控正式合并。本文及所有候选输出均不构成 M3 接受；止于 M3。
"""
    (OUT / "delivery.md").write_text(delivery, encoding="utf-8", newline="\n")

    final_locks = []
    for path in sorted(OUT.rglob("*")):
        if path.is_file() and path.name != "output-locks.json":
            final_locks.append({"path": path.relative_to(OUT).as_posix(), "sha256": sha_file(path), "bytes": path.stat().st_size})
    write_json(OUT / "output-locks.json", {"count": len(final_locks), "files": final_locks})

    print(json.dumps({
        "output": rel(OUT), "files": len(output_locks) + 1, "item_note_diffs": handoff["item_note_successors"],
        "NAME_rows": len(name_additions), "FORM_rows": 1, "ZHOR_rows": len(origin_additions),
        "org_inputs": len(m2_additions), "formal_writes": False, "conflicts": len(conflicts),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
